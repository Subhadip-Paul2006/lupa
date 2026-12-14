"""Looks after contributors. Run by .github/workflows/community.yml.

  community.py draw DIR   a card for everyone with a merged pull request, and the wall of contributors
  community.py act        assigns issues to the people whose open pull request closes them, and thanks
                          people for their first merged pull request (--dry-run only says what it would do)
  community.py board      puts open issues of every Lupa repository on the roadmap board and writes there who is
                          working on them; needs PROJECT_TOKEN, a token that may write the organisation's projects

Pull requests are read from every public Lupa repository; only issues in uselupa/lupa are assigned. The
script never runs or checks out anything from a pull request."""
import base64, json, os, re, sys, urllib.error, urllib.request

ORG, HOME = "uselupa", "uselupa/lupa"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
RAW = f"https://raw.githubusercontent.com/{HOME}/community"
BOARD_NUMBER = 2
CREATOR = "ihakhverdiyev-dev"  # first on the wall, not counted as a contributor
BOARD = f"https://github.com/orgs/{ORG}/projects/{BOARD_NUMBER}"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

from stats_svg import FOX

QUERY = """query($org:String!){organization(login:$org){repositories(first:30,privacy:PUBLIC){nodes{nameWithOwner
pullRequests(first:100,orderBy:{field:CREATED_AT,direction:DESC}){nodes{number title body url state merged mergedAt
authorAssociation assignees{totalCount} author{login __typename avatarUrl(size:160)}
closingIssuesReferences(first:10){nodes{number repository{nameWithOwner}}}}}}}}}"""


def api(path, data=None, token=TOKEN):
    req = urllib.request.Request("https://api.github.com/" + path, headers={"Accept": "application/vnd.github+json"},
                                 data=None if data is None else json.dumps(data).encode())
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def pulls():
    answer = api("graphql", {"query": QUERY, "variables": {"org": ORG}})
    if answer.get("errors"):
        raise SystemExit(answer["errors"])
    found = []
    for repo in answer["data"]["organization"]["repositories"]["nodes"]:
        for pr in repo["pullRequests"]["nodes"]:
            author = pr["author"]
            if not author or author["__typename"] != "User" or pr["authorAssociation"] in ("OWNER", "MEMBER"):
                continue
            issues = {n["number"] for n in pr["closingIssuesReferences"]["nodes"] if n["repository"]["nameWithOwner"] == HOME}
            short = r"|#" if repo["nameWithOwner"] == HOME else ""
            for number in re.findall(rf"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?|refs?|references?|part of):?\s+(?:{HOME}#|https://github\.com/{HOME}/issues/{short})(\d+)", pr["body"] or ""):
                issues.add(int(number))
            closes = {(n["repository"]["nameWithOwner"], n["number"]) for n in pr["closingIssuesReferences"]["nodes"]} | {(HOME, n) for n in issues}
            found.append({**pr, "repo": repo["nameWithOwner"], "closes": closes, "login": author["login"], "avatar": author["avatarUrl"], "issues": sorted(issues)})
    return found


def people(prs):
    """Everyone with a merged pull request, in the order they joined. Not the creator, who is first on the wall anyway."""
    by = {}
    for pr in sorted((p for p in prs if p["merged"] and p["login"] != CREATOR), key=lambda p: p["mergedAt"]):
        person = by.setdefault(pr["login"], {"login": pr["login"], "avatar": pr["avatar"], "first": pr, "merged": 0})
        person["merged"] += 1
    return [{**p, "number": i + 1} for i, p in enumerate(by.values())]


def picture(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return f"data:{r.headers.get_content_type()};base64,{base64.b64encode(r.read()).decode()}"


def card(p, image):
    size = min(38, int(430 / (0.6 * max(len(p["login"]), 1))))
    when = p["first"]["mergedAt"][:10]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="760" height="240" viewBox="0 0 760 240" role="img" aria-label="Lupa contributor number {p['number']}: {p['login']}">
<defs><clipPath id="a"><circle cx="126" cy="120" r="62"/></clipPath><clipPath id="c"><rect width="760" height="240" rx="22"/></clipPath>
<radialGradient id="g" gradientUnits="userSpaceOnUse" cx="126" cy="120" r="300"><stop stop-color="#FF6B4A" stop-opacity=".38"/><stop offset="1" stop-color="#FF6B4A" stop-opacity="0"/></radialGradient>
<linearGradient id="s"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#FFC857" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<pattern id="d" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#F8EEE9" fill-opacity=".06"/></pattern></defs>
<style>.r{{transform-origin:126px 120px;animation:r 14s linear infinite}}@keyframes r{{to{{transform:rotate(360deg)}}}}.s{{animation:s 5s ease-in-out infinite}}@keyframes s{{0%,35%{{transform:translateX(-320px)}}80%,100%{{transform:translateX(860px)}}}}@media(prefers-reduced-motion:reduce){{.r,.s{{animation:none}}.s{{opacity:0}}}}</style>
<g clip-path="url(#c)"><rect width="760" height="240" fill="#1C0F23"/><rect width="760" height="240" fill="url(#d)"/><rect width="760" height="240" fill="url(#g)"/>
<text x="742" y="222" text-anchor="end" font-family="{FONT}" font-size="190" font-weight="800" fill="#F8EEE9" fill-opacity=".05">{p['number']}</text>
<rect class="s" width="260" height="240" fill="url(#s)" transform="skewX(-18)"/></g>
<rect x=".5" y=".5" width="759" height="239" rx="22" fill="none" stroke="#3d2c44"/>
<circle class="r" cx="126" cy="120" r="72" fill="none" stroke="#FF6B4A" stroke-width="3" stroke-dasharray="90 23.1" stroke-linecap="round"/>
<image href="{image}" x="64" y="58" width="124" height="124" clip-path="url(#a)"/>
<g transform="translate(232 46) scale(.8)"><path d="{FOX}" fill="#FF6B4A"/></g>
<text x="266" y="64" font-family="{FONT}" font-size="15" font-weight="700" fill="#FF6B4A" letter-spacing="1.5">LUPA CONTRIBUTOR #{p['number']}</text>
<text x="232" y="122" font-family="{FONT}" font-size="{size}" font-weight="800" fill="#F8EEE9" letter-spacing="-.5">{p['login']}</text>
<text x="232" y="156" font-family="{FONT}" font-size="16" fill="#cdbfc9">First pull request merged on {when}</text>
<text x="232" y="190" font-family="{FONT}" font-size="14" font-weight="600" fill="#FFC857">Part of the code that watches running programs</text>
</svg>
"""


def wall(everyone, images):
    per, step = 8, 112
    everyone = [{"login": CREATOR}] + everyone
    count = len(everyone) + 1  # the last place is for the reader
    width, height = min(count, per) * step, ((count - 1) // per + 1) * 136
    cells, clips = [], []
    for i in range(count):
        x, y = i % per * step + step // 2, i // per * 136 + 44
        if i < len(everyone):
            login = everyone[i]["login"]
            name = login if len(login) <= 14 else login[:13] + "…"
            creator = login == CREATOR
            ring = "#FFC857" if creator else "#FF6B4A"
            role = "creator" if creator else f"contributor #{everyone[i]['number']}"
            clips.append(f'<clipPath id="p{i}"><circle cx="{x}" cy="{y}" r="34"/></clipPath>')
            cells.append(f'<image href="{images[login]}" x="{x - 34}" y="{y - 34}" width="68" height="68" clip-path="url(#p{i})"/><circle cx="{x}" cy="{y}" r="37" fill="none" stroke="{ring}" stroke-width="{3 if creator else 2}"/>'
                         f'<text x="{x}" y="{y + 58}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="600" fill="#8b7c8e">{name}</text>'
                         f'<text x="{x}" y="{y + 74}" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{ring}">{role}</text>')
        else:
            cells.append(f'<circle cx="{x}" cy="{y}" r="36" fill="none" stroke="#FF6B4A" stroke-width="2" stroke-dasharray="6 6"/><path d="M{x - 9} {y}h18M{x} {y - 9}v18" stroke="#FF6B4A" stroke-width="2.5" stroke-linecap="round"/>'
                         f'<text x="{x}" y="{y + 58}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="#FF6B4A">you?</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{len(everyone)} people make Lupa"><defs>{"".join(clips)}</defs>{"".join(cells)}</svg>\n'


def draw(folder):
    everyone = people(pulls())
    images = {CREATOR: picture(api(f"users/{CREATOR}")["avatar_url"] + "&s=160")}
    os.makedirs(os.path.join(folder, "cards"), exist_ok=True)
    for p in everyone:
        images[p["login"]] = picture(p["avatar"])
        with open(os.path.join(folder, "cards", p["login"] + ".svg"), "w") as f:
            f.write(card(p, images[p["login"]]))
    with open(os.path.join(folder, "wall.svg"), "w") as f:
        f.write(wall(everyone, images))
    print(f"{len(everyone)} contributors")


def thanks(p):
    return f"""<!-- lupa-first-merge:{p['login']} -->
@{p['login']}, you are **Lupa contributor #{p['number']}**. 🦊

<img src="{RAW}/cards/{p['login']}.svg" alt="Lupa contributor #{p['number']}: {p['login']}" width="640">

Thank you. Your work is now part of Lupa, and you are on the [wall of contributors](https://github.com/{HOME}#contributors).

Want another one? Take anything from **To do** on the [roadmap]({BOARD}), or tell us here what you enjoy working on and we will look for something that fits."""


def act(dry):
    prs = pulls()
    for pr in prs:
        # GitHub only lets us assign someone to an issue they have written on, but always to their own pull request.
        if pr["state"] == "OPEN" and pr["repo"] == HOME and not pr["assignees"]["totalCount"]:
            if not dry:
                api(f"repos/{HOME}/issues/{pr['number']}/assignees", {"assignees": [pr["login"]]})
            print(f"pull request #{pr['number']} {'would go' if dry else '->'} {pr['login']}")
        for number in pr["issues"] if pr["state"] == "OPEN" else []:
            try:
                issue = api(f"repos/{HOME}/issues/{number}")
            except urllib.error.HTTPError:
                continue
            if issue["state"] != "open" or issue["assignees"] or "pull_request" in issue:
                continue
            if dry:
                print(f"would assign #{number} to {pr['login']}")
                continue
            # GitHub leaves out people it does not let us assign: anyone who has not written on the issue yet.
            now = api(f"repos/{HOME}/issues/{number}/assignees", {"assignees": [pr["login"]]})["assignees"]
            print(f"#{number} -> {pr['login']}: {'assigned' if now else 'GitHub did not allow it'}")
    for p in people(prs):
        first = p["first"]
        place = first["number"] if first["repo"] == HOME else next(iter(first["issues"]), None)
        if place is None:
            continue
        comments = api(f"repos/{HOME}/issues/{place}/comments?per_page=100")
        if any(f"lupa-first-merge:{p['login']} " in (c["body"] or "") and c["user"]["type"] == "Bot" for c in comments):
            continue
        if dry:
            print(f"would write on #{place}:\n{thanks(p)}")
        else:
            api(f"repos/{HOME}/issues/{place}/comments", {"body": thanks(p)})
            print(f"thanked {p['login']} on #{place}")


def board(dry):
    token = os.environ.get("PROJECT_TOKEN", "")
    if not token:
        print("::notice::No PROJECT_TOKEN secret: issues of the other repositories were not put on the board")
        return

    def graphql(query, **variables):
        answer = api("graphql", {"query": query, "variables": variables}, token)
        if answer.get("errors"):
            raise SystemExit("::error::" + "; ".join(e["message"] for e in answer["errors"]))
        return answer["data"]

    found = graphql("""query($org:String!,$board:Int!){organization(login:$org){projectV2(number:$board){id}
repositories(first:30,privacy:PUBLIC){nodes{nameWithOwner issues(first:100,states:OPEN,orderBy:{field:CREATED_AT,direction:DESC}){nodes{
id number projectItems(first:20,includeArchived:true){nodes{project{id}}}}}}}}}""", org=ORG, board=BOARD_NUMBER)["organization"]
    project = found["projectV2"]["id"]
    for repo in found["repositories"]["nodes"]:
        for issue in repo["issues"]["nodes"]:
            if any(item["project"]["id"] == project for item in issue["projectItems"]["nodes"]):
                continue
            if not dry:
                graphql("mutation($p:ID!,$i:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$i}){item{id}}}", p=project, i=issue["id"])
            print(f"{'would add' if dry else 'added'} {repo['nameWithOwner']}#{issue['number']}")

    # Who is working on an issue. The Assignees field stays empty for people who never wrote on the issue.
    working = {}
    for pr in pulls():
        if pr["state"] == "OPEN" or pr["merged"]:
            for issue in pr["closes"]:
                names = working.setdefault(issue, [])
                if "@" + pr["login"] not in names:
                    names.insert(0, "@" + pr["login"])
    after = None
    while True:
        page = graphql("""query($p:ID!,$after:String){node(id:$p){... on ProjectV2{field(name:"Contributor"){... on ProjectV2FieldCommon{id}}
items(first:100,after:$after){pageInfo{hasNextPage endCursor} nodes{id content{... on Issue{number repository{nameWithOwner}}}
now:fieldValueByName(name:"Contributor"){... on ProjectV2ItemFieldTextValue{text}}}}}}}""", p=project, after=after)["node"]
        if not page["field"]:
            print("::warning::The board has no text field called Contributor")
            return
        for item in page["items"]["nodes"]:
            content = item["content"] or {}
            names = ", ".join(working.get((content["repository"]["nameWithOwner"], content["number"]), [])) if content.get("number") else ""
            if not names or names == (item["now"] or {}).get("text"):
                continue
            if not dry:
                graphql("""mutation($p:ID!,$i:ID!,$f:ID!,$t:String!){updateProjectV2ItemFieldValue(input:{projectId:$p,itemId:$i,fieldId:$f,
value:{text:$t}}){projectV2Item{id}}}""", p=project, i=item["id"], f=page["field"]["id"], t=names)
            print(f"{'would write' if dry else 'wrote'} {names} on {content['repository']['nameWithOwner']}#{content['number']}")
        if not page["items"]["pageInfo"]["hasNextPage"]:
            return
        after = page["items"]["pageInfo"]["endCursor"]


if __name__ == "__main__":
    if sys.argv[1] == "draw":
        draw(sys.argv[2])
    else:
        {"act": act, "board": board}[sys.argv[1]]("--dry-run" in sys.argv)
