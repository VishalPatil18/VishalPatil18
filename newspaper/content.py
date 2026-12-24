"""Everything the newspaper says. Edit this file, then run: python3 newspaper/build.py

Text is placed into HTML, so write a literal & as &amp;.
Image keys (e.g. "tomato") name files in newspaper/assets/."""

# ---------------------------------------------------------------- identity and links
NAME = ("Vishal", "Patil")
TAGLINE = "I turn coffee into code to automate manual workflows with agents."
ROLES = [  # (Material Design Icon, label)
    ("robot", "AI Engineer"), ("airplane", "Traveller"), ("gamepad-variant", "Gamer"), ("rocket-launch", "Indie Dev")]
GITHUB_USER = "VishalPatil18"
PORTFOLIO = "https://vishalpatil.tech/"
CV = "https://drive.google.com/file/d/1wMjtnOmRG84amiXPiJCJt2TkGgyiYZnw/view?usp=drive_link"
MAIL = "mailto:hire.vishalpatil@gmail.com"
AVAILABLE_FROM = "Jan 2027"

# ---------------------------------------------------------------- masthead and portrait
PAPER_NAME = "The Vishal Times"
DATELINE = ("College Park", "All about Vishal in the news", "Open to relocate")
TICKER = [  # exactly three lines, shown in turn
    "Featured on CNBC News for building VAi", "3x AWS Certified", "Open to full-time roles starting Jan 2027"]
PORTRAIT_NOTES = (["sharp eye", "for evals"], ["agents on", "the brain"], ["runs on", "coffee"])
PORTRAIT_CAPTION = "Fig. 1. The engineer himself."

# ---------------------------------------------------------------- in the news
CNBC = {
    "url": "https://www.cnbc.com/2026/04/30/these-2-job-seekers-built-ai-chatbots-to-talk-to-recruiters-for-them.html",
    "kicker": "Press · CNBC", "title": "Featured in CNBC for building VAi", "image": "cnbc",
    "text": "CNBC News featured Vishal Patil for building VAi, an AI chatbot that talks to recruiters.",
    "footer": "April 30, 2026 · Read the article ↗", "alt": "Featured on CNBC News for building VAi"}
CERTIFICATION = {
    "url": "https://www.credly.com/users/vishal-patil.43e111ef/badges/credly",
    "kicker": "Certification · AWS", "title": "Now three times AWS certified",
    "badges": ["aws-saa", "aws-aip", "aws-ccp"],
    "text": "Solutions Architect Associate, AI Practitioner and Cloud Practitioner.",
    "footer": "Badges on Credly ↗",
    "alt": "3x AWS Certified: Solutions Architect Associate, AI Practitioner, Cloud Practitioner"}
AWARDS = [  # three: (kicker, title, description)
    ("Schindler · Oct 2019", "Schindler Igniting Minds Scholarship",
     "Top 30 across India. Sponsored my Bachelor of Technology at VJTI, Mumbai."),
    ("Publicis Sapient · Jul 2022", "Jumpstart 2022",
     "Selected through a nationwide hackathon, Top 200 of 28,000+. Delhi."),
    ("AWS · US region", "Breaking Barriers Hackathon Finalist",
     "Finished in the top 10 among more than 200 teams in the US region."),
]

# ---------------------------------------------------------------- projects (two per row)
PROJECTS = [  # (name, image key for <key>-logo and <key>-card, url, tags)
    ("Tomato", "tomato", "https://tomato.v-ai.org/", ["Agents", "Mac", "Browser"]),
    ("vmarker", "vmarker", "https://vmarker.tech/", ["Video", "Search"]),
    ("Heron", "heron", "https://github.com/VishalPatil18/heron", ["Phishing", "PyTorch", "CNN"]),
    ("ProBot", "probot", "https://github.com/VishalPatil18/probot", ["SaaS", "Chatbot", "Hiring"]),
]

# ---------------------------------------------------------------- by the numbers: (value, label, note, url)
STATS_TOP = [  # two, after the live profile views and contributions
    ("8,000+", "Downloads", "ProBot and Throughspec on npm and PyPI", "https://github.com/VishalPatil18/throughspec"),
    ("2,000+", "ProBot users", "People who have used ProBot", "https://github.com/VishalPatil18/probot"),
]
STATS_BOTTOM = [  # three
    ("900+", "Tomato downloads", "Of the Mac native agent browser", "https://tomato.v-ai.org/"),
    ("3+", "Years of experience", "With Fortune 500s like BNY and PwC", "https://vishalpatil.vercel.app/experience"),
    ("10+", "Blogs and articles", "Sharing knowledge with the community", "https://vishalpatil.vercel.app/social"),
]

# ---------------------------------------------------------------- experience article
HEADLINE = "Untested bots no more: engineer puts evaluation on autopilot"
BYLINE = "AI Software Engineer, Division of IT, University of Maryland ↗"
ARTICLE_URL = "https://it.umd.edu/"
LEAD = ("COLLEGE PARK. As AI Software Engineer at the Division of IT, University of Maryland (Oct 2025 – Present), "
        "Vishal Patil found bot configs going live untested. He built RAGAS evaluations with auto-generated Q&amp;A "
        "sets per bot, raising faithfulness from 0.83 to 0.91, a 9.64% improvement.")
STORY = [  # (subheading, paragraph)
    ("The graph", "Vector search missed prerequisite chains, so he built spaCy Named Entity Recognition relation extraction into a Neo4j graph across RAG pipelines for all the chatbots, improving multi-hop accuracy by 4.1%."),
    ("The dashboard", "Chatbot evaluation runs were manual and hard to compare, so he automated the process and created a dashboard with config diffs, cutting review time from 10 minutes to 40 seconds (94% developer time saved)."),
    ("The night shift", "Bug triage was manual, so he automated bug detection and fixes using Playwright in CI/CD. On every developer commit, Claude detects and fixes bugs and creates merge requests for human approval."),
    ("The pipeline", "Manual evals didn’t scale, so he orchestrated an async SNS/SQS Lambda pipeline that runs question generation, RAG answering, scoring and storage in one click on AWS."),
]
EMPLOYERS = [  # three: (logo key, name, role, period, url)
    ("umd", "University of Maryland", "AI Software Engineer, Division of IT. MEng Software Engineering, Jan 2025 – Dec 2026, GPA 3.78/4.0.", "Oct 2025 – Present", "https://umd.edu/"),
    ("bny", "Bank of New York", "Software Engineer I.", "Previously", "https://www.bny.com/corporate/global/en.html"),
    ("pwc", "PwC", "Technology Consultant Intern.", "Previously", "https://www.pwc.com/us/en.html"),
]

# ---------------------------------------------------------------- off the record
# Icons: "si:<slug>" from simpleicons.org, "mdi:<name>" from pictogrammers.com/library/mdi
FAVOURITE_TECH = [("si:framer", "Framer"), ("si:nextdotjs", "Next.js"), ("si:python", "Python"), ("si:typescript", "TypeScript")]
INTERESTS = [("mdi:chess-knight", "Chess"), ("mdi:book", "Reading"), ("mdi:airplane", "Travel"), ("mdi:gamepad-variant", "Video Games")]
TOOLS = [("mdi:robot", "Claude Code"), ("si:figma", "Figma"), ("mdi:keyboard", "Monkeytype"), ("si:notion", "Notion"),
         ("mdi:microsoft-visual-studio-code", "VS Code"), ("si:vercel", "Vercel"), ("si:github", "GitHub"), ("si:perplexity", "Perplexity")]

# ---------------------------------------------------------------- get in touch (three per row)
SOCIALS = [  # (label, icon, url)
    ("Mail", "si:gmail", MAIL),
    ("LinkedIn", "mdi:linkedin", "https://linkedin.com/in/vishalrameshpatil"),
    ("Hugging Face", "si:huggingface", "https://huggingface.co/vishalpatil-18"),
    ("Medium", "si:medium", "https://medium.com/@vishalpatil18"),
    ("Hashnode", "si:hashnode", "https://vishalpatil.hashnode.dev/"),
    ("Monkeytype", "mdi:keyboard", "https://monkeytype.com/profile/VishalPatil"),
]
