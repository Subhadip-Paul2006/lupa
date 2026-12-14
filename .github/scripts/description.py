"""Holds a pull request until three things are there. Run by .github/workflows/community.yml
of every Lupa repository.

  description.py OWNER/REPO [--dry-run]

1. The author starred uselupa/lupa.
2. The description says how the change was tested.
3. The author wrote on the issue the pull request closes or names with "Refs uselupa/lupa#1", so others see it is taken. GitHub only lets us assign
   people who did that, and this assigns them when the issue is in the same repository.

Until then the pull request has the label "needs info", and the required status "ready for review" keeps the merge
button closed. Every open pull request gets that status, because a missing one also blocks. It only reads text: it never checks out or runs anything
from a pull request."""
import json, os, re, sys, urllib.error, urllib.request

LABEL = "needs info"
STATUS = "ready for review"  # required by the rules of the main branch
MARK = "<!-- lupa-needs-info -->"
CREATOR = "ihakhverdiyev-dev"  # GitHub tells a workflow "contributor" instead of "member" when the membership is private
SLACK = "https://join.slack.com/t/uselupa/shared_invite/zt-4kc141ph1-OQWnCgz~rBDsYgsae9HKsw"
STAR = 'First, star the project: https://github.com/uselupa/lupa. Lupa is free and open source, and stars are how other people find it.'
TEST = 'Fill in "How was it tested?" in the description: the commands you ran and what you saw.'
ISSUE = 'Leave a short comment on {}, for example "I\'m on it", so others see it is taken and we can assign you.'


SHORT = {STAR: "star", TEST: "test result", ISSUE: "comment on the issue"}


def message(login, missing, first):
    lines = [MARK, f"Hi @{login}, {'welcome to Lupa and thank you for your first pull request!' if first else 'thank you for the pull request!'}"]
    if not missing:
        lines += ["", "Everything is here. A maintainer looks at it next."]
    if missing:
        lines += ["", "Before we can merge it, please:", "", *(f"- {item}" for item in missing),
                  "", "**When you are finished, write \"done\" in a comment on this pull request.** I check again within a minute or two and update this list. The merge button stays closed until everything is here."]
    lines += ["", f"You are also invited to our Slack, where contributors ask questions and talk about what comes next: [join the Lupa community]({SLACK})."]
    return "\n".join(lines)


def named(body):
    """The numbers of the uselupa/lupa issues named like "Refs uselupa/lupa#65". GitHub does not count "Refs" as a link, so they are not in its own list."""
    text = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    return sorted({int(n) for n in re.findall(r"(?i)\b(?:refs?|references?|part of):?\s+(?:uselupa/lupa#|https://github\.com/uselupa/lupa/issues/)(\d+)", text)})


def tested(body):
    """Does the description say how the change was tested?"""
    text = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    text = "\n".join(line for line in text.splitlines() if not re.match(r"\s*[-*] \[[ xX]\]", line))
    parts = re.split(r"(?m)^#{1,6}\s+(.*)$", text)
    for heading, content in zip(parts[1::2], parts[2::2]):
        if re.search(r"(?i)\btest|verif", heading):
            if len(re.sub(r"\W", "", content)) >= 15:
                return True
    # Written without the template: a part that starts with "Validation:" or "Testing:" and says something.
    part = re.search(r"(?im)^\W*(?:validation|testing|tests|tested|verification)\b\W*", text)
    if part and len(re.sub(r"\W", "", text[part.end():])) >= 40:
        return True
    # Written without the template: a command, its output or a picture next to a word about testing.
    if not re.search(r"(?i)\b(tested|tests?|verified|verif\w+|ran|checked|output|screenshots?)\b", text):
        return False
    return bool(re.search(r"```|!\[|<img", text)
                or re.search(r"(?im)^.*\b(tested|verified|ran|checked)\b.*`[^`]+`.*$", text))


def main(repo, dry):
    def api(path, data=None, method=None):
        request = urllib.request.Request("https://api.github.com/" + path, method=method,
                                         data=None if data is None else json.dumps(data).encode(),
                                         headers={"Accept": "application/vnd.github+json", "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]})
        with urllib.request.urlopen(request, timeout=30) as answer:
            return json.loads(answer.read() or "null")

    owner, name = repo.split("/")
    answer = api("graphql", {"query": """query($owner:String!,$name:String!){repository(owner:$owner,name:$name){
pullRequests(states:OPEN,first:100){nodes{number headRefOid commits(last:1){nodes{commit{status{contexts{context state description}}}}} body isDraft createdAt authorAssociation author{login __typename}
labels(first:20){nodes{name}} assignees{totalCount} closingIssuesReferences(first:5){nodes{number state repository{nameWithOwner}
author{login} assignees(first:10){nodes{login}} comments(last:100){nodes{author{login}}}}}}}}}""", "variables": {"owner": owner, "name": name}})
    if answer.get("errors"):
        raise SystemExit("::error::" + "; ".join(problem["message"] for problem in answer["errors"]))
    seen, stars = set(), {}

    def starred(login):
        """Looks in the public list of the person, newest first: the token of a workflow may not read who starred a project."""
        if login not in stars:
            stars[login] = False
            for page in range(1, 11):
                projects = api(f"users/{login}/starred?per_page=100&page={page}")
                if any(project["full_name"] == "uselupa/lupa" for project in projects):
                    stars[login] = True
                if stars[login] or len(projects) < 100:
                    break
        return stars[login]

    def issue_named(number):
        """The same shape as GitHub's own list of linked issues; None when there is no such issue."""
        place = f"repos/uselupa/lupa/issues/{number}"
        try:
            one = api(place)
            if "pull_request" in one:
                return None
            wrote = api(place + "/comments?per_page=100")
        except urllib.error.HTTPError as problem:
            if problem.code in (404, 410):
                return None
            raise
        return {"number": number, "state": one["state"].upper(), "repository": {"nameWithOwner": "uselupa/lupa"}, "author": one["user"],
                "assignees": {"nodes": one["assignees"]}, "comments": {"nodes": [{"author": c["user"]} for c in wrote]}}

    def merged_before(login):
        return api(f"search/issues?q=is:pr+is:merged+org:uselupa+author:{login}&per_page=1")["total_count"] > 0

    def status(pr, ready, text):
        now = (pr["commits"]["nodes"][0]["commit"]["status"] or {"contexts": []})["contexts"]
        state = "success" if ready else "failure"
        if (state.upper(), text) not in [(one["state"], one["description"]) for one in now if one["context"] == STATUS]:
            print(f"#{pr['number']}: {STATUS}: {state}, {text}")
            if not dry:
                api(f"repos/{repo}/statuses/{pr['headRefOid']}", {"state": state, "context": STATUS, "description": text})

    for pr in sorted(answer["data"]["repository"]["pullRequests"]["nodes"], key=lambda one: one["number"]):
        author = pr["author"]
        if not author or author["__typename"] != "User" or pr["authorAssociation"] in ("OWNER", "MEMBER") or author["login"] == CREATOR:
            status(pr, True, "Nothing is missing")
            continue
        login, number, path = author["login"], pr["number"], f"repos/{repo}/issues/{pr['number']}"
        if not pr["assignees"]["totalCount"]:
            print(f"assign #{number} to its author {login}")
            if not dry:
                api(path + "/assignees", {"assignees": [login]})
        first = login not in seen and pr["authorAssociation"] in ("NONE", "FIRST_TIMER", "FIRST_TIME_CONTRIBUTOR") and not merged_before(login)
        seen.add(login)
        missing = [] if starred(login) else [STAR]
        if not tested(pr["body"]):
            missing.append(TEST)
        silent = []
        linked = pr["closingIssuesReferences"]["nodes"]
        for wanted in named(pr["body"]):
            if not any(one["number"] == wanted and one["repository"]["nameWithOwner"] == "uselupa/lupa" for one in linked):
                linked = linked + [one for one in [issue_named(wanted)] if one]
        for issue in linked:
            where = issue["repository"]["nameWithOwner"]
            assigned = [person["login"] for person in issue["assignees"]["nodes"]]
            wrote = login in [c["author"]["login"] for c in issue["comments"]["nodes"] if c["author"]] + [(issue["author"] or {}).get("login")]
            if issue["state"] != "OPEN" or login in assigned:
                continue
            if not wrote:
                silent.append(f"{where}#{issue['number']}")
            elif where == repo and not assigned:
                print(f"assign #{issue['number']} to {login}")
                if not dry:
                    api(f"repos/{repo}/issues/{issue['number']}/assignees", {"assignees": [login]})
        names = [SHORT[item] for item in missing] + ([SHORT[ISSUE]] if silent else [])
        if silent:
            missing.append(ISSUE.format(" and ".join(silent)))
        if pr["isDraft"]:
            if dry:
                print(f"#{number} is a draft and left alone; missing: {missing}")
            status(pr, True, "Nothing is missing")
            continue
        status(pr, not missing, "Missing: " + ", ".join(names) + ". Then comment \"done\" here" if missing else "Nothing is missing")
        labelled = LABEL in [label["name"] for label in pr["labels"]["nodes"]]
        if missing and not labelled:
            print(f"#{number}: needs info: {missing}")
            if not dry:
                try:
                    api(f"repos/{repo}/labels", {"name": LABEL, "color": "D9A514", "description": "Waiting for the author: see the comment in the pull request"})
                except urllib.error.HTTPError as problem:
                    if problem.code != 422:  # 422: the label is already there
                        raise
                api(path + "/labels", {"labels": [LABEL]})
        if labelled and not missing:
            print(f"#{number}: complete")
            if not dry:
                api(f"{path}/labels/{LABEL.replace(' ', '%20')}", method="DELETE")
        if dry:
            continue
        talk = api(path + "/comments?per_page=100")
        if missing and talk and talk[-1]["user"]["type"] != "Bot" and re.match(r"\W*done\b", talk[-1]["body"] or "", re.I):
            print(f"#{number}: answer \"done\"")  # once: after this the last comment is ours
            api(path + "/comments", {"body": f"Thanks, I checked again. Still missing from @{login}:\n\n" + "\n".join(f"- {item}" for item in missing)})
        mine = [c for c in talk if MARK in (c["body"] or "") and c["user"]["type"] == "Bot"]
        if not mine and (missing or first):
            api(path + "/comments", {"body": message(login, missing, first)})
        elif mine and mine[0]["body"].strip() != message(login, missing, "welcome to Lupa" in mine[0]["body"]).strip():
            api(f"repos/{repo}/issues/comments/{mine[0]['id']}", {"body": message(login, missing, "welcome to Lupa" in mine[0]["body"])}, method="PATCH")


if __name__ == "__main__":
    main(sys.argv[1], "--dry-run" in sys.argv)
