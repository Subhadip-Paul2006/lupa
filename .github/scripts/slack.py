"""Shows issues and pull requests in Slack as cards that stay up to date, and congratulates everyone on
their first merged pull request. Run by .github/workflows/community.yml.

  slack.py FILE             posts and updates cards. FILE remembers which card belongs to which issue
  slack.py FILE --dry-run   prints the cards and changes nothing

Needs SLACK_BOT_TOKEN, a bot token with chat:write, chat:write.public and chat:write.customize.
Titles and texts are written by anyone on GitHub: everything goes through esc(), so nobody can ping the channel."""
import json, os, re, sys, time, urllib.error, urllib.request

from community import HOME, ORG, RAW, api, people, pulls

ISSUES, PULLS, EVERYONE = "#issues", "#pull-requests", "#general"
ART = f"https://raw.githubusercontent.com/{ORG}/lupa/main/docs/brand/slack"
LOOK = "2"  # change it when the cards look different, and every card in Slack is drawn again
MANY = 6  # more new issues than this in one go become one message, not a flood

QUERY = """query($org:String!){organization(login:$org){repositories(first:30,privacy:PUBLIC){nodes{name
issues(first:60,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{number title body url state stateReason createdAt author{login}
labels(first:20){nodes{name}} assignees(first:3){nodes{login}}
closedByPullRequestsReferences(first:3){nodes{merged author{login __typename}}}}}
pullRequests(first:40,orderBy:{field:UPDATED_AT,direction:DESC}){nodes{number title body url state isDraft createdAt author{login __typename}}}}}}}"""

KINDS = {  # picture, colour, words
    "good first issue": ("first", "#7057FF", "Good first issue"),
    "bug": ("bug", "#FF6B4A", "Bug"),
    "documentation": ("docs", "#3B82F6", "Guide"),
    "enhancement": ("idea", "#FFC857", "Idea"),
}


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def summary(body):
    """The first real sentence or two of the text, without Markdown."""
    body = re.sub(r"<!--.*?-->|```.*?```", "", body or "", flags=re.S)
    for part in re.split(r"\n\s*\n", body):
        part = " ".join(part.split())
        if not part or part[0] in "#|>-*[" or re.match(r"(?i)(close|fix|resolve)[sd]?e?s? ", part):
            continue
        part = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", part).replace("`", "").replace("*", "")
        return part if len(part) <= 190 else part[:190].rsplit(" ", 1)[0] + " …"
    return ""


def context(text):
    return {"type": "context", "elements": [{"type": "mrkdwn", "text": text}]}


def button(text, url, primary=False):
    return {"type": "button", "text": {"type": "plain_text", "text": text, "emoji": True}, "url": url, **({"style": "primary"} if primary else {})}


def layout(art, colour, top, item, foot, buttons):
    text = f"*<{item['url']}|{esc(item['title'])}>*"
    if summary(item["body"]):
        text += "\n" + esc(summary(item["body"]))
    blocks = [context(top), {"type": "section", "text": {"type": "mrkdwn", "text": text},
              "accessory": {"type": "image", "image_url": f"{ART}/{art}.png", "alt_text": art}}, context(foot)]
    if buttons:
        blocks.append({"type": "actions", "elements": buttons})
    return {"text": "", "attachments": [{"color": colour, "fallback": esc(item["title"]), "blocks": blocks}]}


def issue_card(repo, issue):
    labels = [n["name"] for n in issue["labels"]["nodes"]]
    art, colour, words = next((KINDS[k] for k in KINDS if k in labels), ("idea", "#FFC857", "Issue"))
    area = next((l[6:] for l in labels if l.startswith("area: ")), "")
    top = f"*{words}*" + (f"  ·  {area}" if area else "")
    where = f"{repo} #{issue['number']}"
    taken = [n["login"] for n in issue["assignees"]["nodes"]]
    if issue["state"] == "CLOSED":
        by = next((p["author"]["login"] for p in issue["closedByPullRequestsReferences"]["nodes"]
                   if p["merged"] and p["author"] and p["author"]["__typename"] == "User"), None)
        solved = issue["stateReason"] == "COMPLETED"
        foot = (f":tada: *Solved by {esc(by)}*" if by else ":white_check_mark: *Solved*") if solved else "Closed without a change"
        return "closed", layout("solved" if solved else art, "#22A06B" if solved else "#8B7C8E", top, issue, f"{foot}  ·  {where}", [])
    if taken:
        return "taken " + ",".join(taken), layout(art, colour, top, issue, f":hammer_and_wrench: *{esc(', '.join(taken))}* is on it  ·  {where}", [button("Follow along", issue["url"])])
    return "free " + words + area, layout(art, colour, top, issue, f":large_green_circle: *Free to take*  ·  {where}",
                           [button("I'll take it", issue["url"] + "#new_comment_field", True), button("Read more", issue["url"])])


def pull_card(repo, pr):
    who = esc(pr["author"]["login"])
    where = f"{repo} #{pr['number']}"
    if pr["state"] == "MERGED":
        return "merged", layout("solved", "#22A06B", "*Merged*", pr, f":tada: *{who}* made Lupa better  ·  {where}", [])
    if pr["state"] == "CLOSED":
        return "closed", layout("pull", "#8B7C8E", "*Pull request*", pr, f"Closed  ·  {where}", [])
    return "open", layout("pull", "#7057FF", "*Pull request*", pr, f":eyes: *{who}* is waiting for a review  ·  {where}", [button("Look at the change", pr["url"] + "/files", True)])


def digest(cards):
    lines = [f"•  <{c['url']}|{esc(c['title'])}>" for c in cards[:15]]
    if len(cards) > 15:
        lines.append(f"and {len(cards) - 15} more")
    blocks = [{"type": "section", "text": {"type": "mrkdwn", "text": f"*{len(cards)} new things to work on*\n" + "\n".join(lines)},
               "accessory": {"type": "image", "image_url": f"{ART}/idea.png", "alt_text": "idea"}},
              {"type": "actions", "elements": [button("Open the roadmap", f"https://github.com/orgs/{ORG}/projects/2", True)]}]
    return {"text": "", "attachments": [{"color": "#FF6B4A", "fallback": f"{len(cards)} new things to work on", "blocks": blocks}]}


def congratulation(p):
    words = f"{p['login']} is Lupa contributor #{p['number']}"
    blocks = [{"type": "section", "text": {"type": "mrkdwn", "text": f":tada: *{esc(p['login'])}* is now *Lupa contributor #{p['number']}*\n"
               f"First merged pull request: <{p['first']['url']}|{esc(p['first']['title'])}>"}},
              {"type": "image", "image_url": f"{RAW}/cards/{p['login']}.png", "alt_text": words},
              context("Say congratulations with a :clap:"),
              {"type": "actions", "elements": [button("Be the next one", f"https://github.com/{HOME}#contributors", True)]}]
    return {"text": "", "attachments": [{"color": "#FFC857", "fallback": words, "blocks": blocks}]}


def online(url):
    """Waits until a picture that was published a moment ago can be opened: Slack refuses a card without it."""
    for _ in range(10):
        try:
            with urllib.request.urlopen(url, timeout=30):
                return True
        except urllib.error.HTTPError:
            time.sleep(6)
    return False


def slack(method, **data):
    request = urllib.request.Request("https://slack.com/api/" + method, data=json.dumps(data).encode(), headers={
        "Content-Type": "application/json; charset=utf-8", "Authorization": "Bearer " + os.environ["SLACK_BOT_TOKEN"]})
    with urllib.request.urlopen(request, timeout=30) as r:
        answer = json.load(r)
    if not answer["ok"]:
        raise SystemExit(f"::error::Slack {method}: {answer['error']}")
    time.sleep(1.1)  # Slack allows about one message a second in a channel
    return answer


def main(path, dry):
    if not dry and not os.environ.get("SLACK_BOT_TOKEN"):
        print("::notice::No SLACK_BOT_TOKEN secret: nothing was sent to Slack")
        return
    known = json.load(open(path)) if os.path.exists(path) else None
    first, known = known is None, known or {}

    def save():
        if not dry:
            with open(path, "w") as f:
                json.dump(known, f, indent=1, sort_keys=True)

    def send(channel, card):
        if dry:
            print(json.dumps({"channel": channel, **card}))
            return ["dry", "run"]
        answer = slack("chat.postMessage", channel=channel, username="Lupa", icon_url=f"{ART}/lupa.png", unfurl_links=False, unfurl_media=False, **card)
        return [answer["channel"], answer["ts"]]

    answer = api("graphql", {"query": QUERY, "variables": {"org": ORG}})
    if answer.get("errors"):
        raise SystemExit("::error::" + "; ".join(e["message"] for e in answer["errors"]))
    fresh = []
    for repo in answer["data"]["organization"]["repositories"]["nodes"]:
        todo = [(i, issue_card, "issue", ISSUES) for i in repo["issues"]["nodes"]]
        todo += [(p, pull_card, "pull", PULLS) for p in repo["pullRequests"]["nodes"] if p["author"] and p["author"]["__typename"] == "User" and not p["isDraft"]]
        for item, draw, kind, channel in todo:
            key, (state, card) = f"{repo['name']}#{item['number']}", draw(repo["name"], item)
            state += f" | {item['title']} | {LOOK}"
            old = known.get(key)
            if old is None:
                if item["state"] != "OPEN" or (first and kind == "issue" and not state.startswith("free Good first issue")):
                    known[key] = {"state": state}  # nothing to show: it was there before the cards, or is over already
                else:
                    fresh.append((item["createdAt"], key, state, channel, card, item))
            elif old["state"] != state:
                if "at" in old:
                    if dry:
                        print("update " + key)
                    else:
                        slack("chat.update", channel=old["at"][0], ts=old["at"][1], **card)
                known[key] = {**old, "state": state}
                save()
    fresh.sort(key=lambda f: f[0])
    issues = [f for f in fresh if f[3] == ISSUES]
    if not first and len(issues) > MANY:
        send(ISSUES, digest([f[5] for f in issues]))
        for f in issues:
            known[f[1]] = {"state": f[2]}
        fresh = [f for f in fresh if f[3] != ISSUES]
        save()
    for _, key, state, channel, card, _ in fresh:
        known[key] = {"state": state, "at": send(channel, card)}
        save()
    for p in people(pulls()):
        key = "contributor " + p["login"]
        if key not in known and (dry or online(f"{RAW}/cards/{p['login']}.png")):
            known[key] = {"at": send(EVERYONE, congratulation(p))}
            print("congratulated " + p["login"])
            save()
    save()
    print(f"{len(fresh)} new cards")


if __name__ == "__main__":
    main(sys.argv[1], "--dry-run" in sys.argv)
