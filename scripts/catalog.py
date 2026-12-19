"""Build the public portfolio from GitHub metadata. Never check out indexed code."""
import base64
import json
import re
import subprocess
import sys
from pathlib import Path

OWNER = "m-ahmadK"
REPO = f"repos/{OWNER}/{OWNER}"
BRANCH = "profile-catalog"
LANGUAGE_TOPICS = {"css": "CSS", "html": "HTML", "javascript": "JavaScript",
                   "typescript": "TypeScript", "python": "Python", "cpp": "C++",
                   "dart": "Dart", "sql": "SQL", "java": "Java", "rust": "Rust"}
IGNORE_TOPICS = {"portfolio", "event-website", "library-management-system"}
LINKS = {"my-portfolio": "https://my-portfolio-nu-one-15.vercel.app"}
EXCLUDE = {x.casefold() for x in (
    OWNER, "SPM-TaskManager", "ai-hackathon-tasks", "E-Clinic-MAD_Project_Flutter",
)}
# Public summaries approved for the profile. Never request private repositories.
FEATURED = [
    ("NeuroLens", "Final year project exploring brain MRI classification and segmentation. Research prototype only.",
     ["Python", "Dart", "SQL"], ["PyTorch", "U-Net", "Image segmentation", "FastAPI", "Flutter", "PostgreSQL"]),
    ("Formpilot", "Desktop testing tool for authorized Google Forms using synthetic data.",
     ["Python"], ["PySide6", "Playwright", "Pydantic", "pytest"]),
]
NAMES = {"Book-Store-Cpp": "Bookstore", "LMS-SQE-Project": "Library management",
         "calculator-cicd-lab": "Calculator API", "my-portfolio": "Portfolio",
         "CampusTechFest-56389": "Campus Tech Fest", "E_Clinic_Health_Care": "E-Clinic desktop"}
EXTRA = {"E_Clinic_Health_Care": ["Swing", "MySQL", "JDBC"],
         "LMS-SQE-Project": ["pytest", "GitHub Actions"]}
LABELS = {"cpp": "C++", "nodejs": "Node.js", "github-actions": "GitHub Actions",
          "rest-api": "REST APIs", "cli": "Command line", "html": "HTML", "css": "CSS",
          "pytorch": "PyTorch", "fastapi": "FastAPI", "postgresql": "PostgreSQL",
          "mysql": "MySQL", "typescript": "TypeScript", "javascript": "JavaScript",
          "sql": "SQL", "ai": "AI", "ui": "UI", "react": "React", "nextjs": "Next.js"}


def api(endpoint, payload=None):
    args = ["gh", "api", endpoint]
    if payload:
        args += ["--method", "PUT", "--input", "-"]
    return json.loads(subprocess.check_output(
        args, input=json.dumps(payload).encode() if payload else None))


def eligible(repo):
    return (repo["owner"]["login"].casefold() == OWNER.casefold()
            and repo["visibility"] == "public" and not repo["private"]
            and not repo["fork"] and not repo["archived"] and not repo["disabled"]
            and repo["name"].casefold() not in EXCLUDE
            and not {"shared", "team-project", "profile-exclude"}.intersection(repo["topics"]))


def collect():
    projects = {}
    page = 1
    while True:
        batch = api(f"users/{OWNER}/repos?type=owner&sort=full_name&per_page=100&page={page}")
        for repo in batch:
            if not eligible(repo):
                continue
            name = repo["name"]
            if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in (".", ".."):
                raise ValueError("Unexpected repository name")
            languages = set(api(f"repos/{OWNER}/{name}/languages"))
            # The LMS HTML is a test report. The portfolio embeds styles and JS.
            if name == "LMS-SQE-Project":
                languages.discard("HTML")
            if name == "E_Clinic_Health_Care":
                languages.add("SQL")
            tools = set(EXTRA.get(name, []))
            if "Dockerfile" in languages:
                languages.remove("Dockerfile")
                tools.add("Docker")
            for topic in repo["topics"]:
                if topic in IGNORE_TOPICS:
                    continue
                if topic in LANGUAGE_TOPICS:
                    languages.add(LANGUAGE_TOPICS[topic])
                    continue
                if re.fullmatch(r"[a-z0-9-]+", topic):
                    tools.add(LABELS.get(topic, topic.replace("-", " ").capitalize()))
            projects[name] = (sorted(languages, key=str.casefold),
                              sorted(tools.difference(languages), key=str.casefold))
        if len(batch) < 100:
            return projects
        page += 1


def safe(text):
    return re.sub(r"([\\`*_\[\]<>!|])", r"\\\1", text)


def render(projects):
    lines = ["# Projects", "", f"[Profile](https://github.com/{OWNER}) · [Languages](#languages) · [Skills](#skills)", ""]
    indexes = [{}, {}]

    def entry(title, summary, languages, tools, link):
        lines.extend([f"### {safe(title)}", "", summary, ""])
        for i, (label, items) in enumerate([("Languages", languages), ("Skills and topics", tools)]):
            values = " · ".join(map(safe, items)) or "Not listed yet"
            lines.extend([f"**{label}**  {values}", ""])
            for item in items:
                indexes[i].setdefault(item, []).append(f"[{safe(title)}]({link})")

    for title, summary, languages, tools in FEATURED:
        entry(title, summary + " **Private source.**", languages, tools, "#" + title.lower())
    lines.extend(["## Public repositories", ""])
    for name in sorted(projects, key=str.casefold):
        link = f"https://github.com/{OWNER}/{name}"
        title = NAMES.get(name, name)
        if title.casefold() in {"neurolens", "formpilot", "languages", "skills", "projects"}:
            title += " repository"
        actions = f"[Source]({link})"
        if name in LINKS:
            actions += f" · [Live site]({LINKS[name]})"
        entry(title, actions, *projects[name], link)
    for heading, index in zip(["Languages", "Skills"], indexes):
        lines.extend([f"## {heading}", ""])
        for item in sorted(index, key=str.casefold):
            lines.append(f"- **{safe(item)}** · " + ", ".join(index[item]))
        lines.extend(["", "[Back to projects](#projects)", ""])
    return "\n".join(lines)


def publish(content):
    endpoint = REPO + "/contents/PROJECTS.md"
    old = api(endpoint + "?ref=" + BRANCH)
    if base64.b64decode(old["content"]) == content:
        print("Catalog unchanged")
        return
    api(endpoint, {"branch": BRANCH, "sha": old["sha"],
                   "message": "Refresh public projects and technology indexes",
                   "content": base64.b64encode(content).decode()})
    print("Updated catalog branch")


if __name__ == "__main__":
    data = render(collect()).encode()
    if sys.argv[1:] == ["--publish"]:
        publish(data)
    else:
        Path("PROJECTS.md").write_bytes(data)
