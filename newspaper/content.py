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
TICKER = [  # scrolls right to left in the black strip
    "Featured on CNBC News for building VAi", "3x AWS Certified", "Open to full-time roles starting Jan 2027",
    "College Park, open to relocate"]
PORTRAIT_NOTES = (["sharp eye", "for evals"], ["agents on", "the brain"], ["runs on", "coffee"])

# ---------------------------------------------------------------- in the news
CNBC = {
    "url": "https://www.cnbc.com/2026/04/30/these-2-job-seekers-built-ai-chatbots-to-talk-to-recruiters-for-them.html",
    "kicker": "Press · CNBC", "title": "Featured in CNBC for building VAi", "image": "cnbc",
    "text": "CNBC News featured Vishal Patil for building VAi, an AI chatbot that talks to recruiters.",
    "footer": "April 30, 2026 · Read the article", "alt": "Featured on CNBC News for building VAi"}
CERTIFICATION = {
    "url": "https://www.credly.com/users/vishal-patil.43e111ef/badges/credly",
    "kicker": "Certification · AWS", "title": "Now three times AWS certified",
    "badges": ["aws-saa", "aws-aip", "aws-ccp"],
    "text": "Solutions Architect Associate, AI Practitioner and Cloud Practitioner.",
    "footer": "July 2026 · Badges on Credly",
    "alt": "3x AWS Certified: Solutions Architect Associate, AI Practitioner, Cloud Practitioner"}
AWARDS = [  # three: (kicker, title, description)
    ("AWS · Oct 2026", "Breaking Barriers Hackathon Finalist",
     "Finished in the top 10 among more than 200 teams in the US region."),
    ("Schindler · Oct 2019", "Schindler Igniting Minds Scholarship",
     "Top 30 across India. Sponsored my Bachelor of Technology at VJTI, Mumbai."),
    ("Publicis Sapient · Jul 2022", "Jumpstart 2022",
     "Selected through a nationwide hackathon, Top 200 of 28,000+. Delhi."),
]

# ---------------------------------------------------------------- projects (two per row)
PROJECTS = [  # (name, image key for <key>-logo and <key>-card, url, tags)
    ("Tomato", "tomato", "https://tomato.v-ai.org/", ["Agents", "Mac", "Browser"]),
    ("vmarker", "vmarker", "https://vmarker.tech/", ["Video", "Search"]),
    ("Heron", "heron", "https://github.com/VishalPatil18/heron", ["Phishing", "PyTorch", "CNN"]),
    ("ProBot", "probot", "https://github.com/VishalPatil18/probot", ["SaaS", "Chatbot", "Hiring"]),
]

# ---------------------------------------------------------------- by the numbers: (value, label, note, url)
DOWNLOADS = (8000, "Downloads", "ProBot and Throughspec, on npm and PyPI", "https://github.com/VishalPatil18/throughspec")
PROBOT_USERS = (2000, "ProBot users", "people who have used ProBot", "https://github.com/VishalPatil18/probot")
TOMATO = (900, "Tomato downloads", "of the Mac native agent browser", "https://tomato.v-ai.org/")
EXPERIENCE = (3, "Years of experience", "with Fortune 500s", "https://vishalpatil.vercel.app/experience")
CAREER = [  # oldest first: (name, short name, role, dates)
    ("PricewaterhouseCoopers", "(PwC)", "Technology Consultant Intern", "May 2022 – Aug 2022"),
    ("Bank of New York", "(BNY)", "Software Engineer I", "Jul 2023 – Dec 2024"),
    ("University of Maryland", "(UMD)", "AI Software Engineer", "Oct 2025 – Dec 2026")]
NEXT = ("Next Adventure?", "", "Open to work", "January 2027")  # the pulsing stop after the last job

# Work experience, from the resume. Each dict is drawn as one graphic.
PASSWORDS = {"at": "BNY", "before": 420, "after": 10, "before_text": ("7 hours", "by hand"), "after_text": ("10 min", "automated"),
             "saved": 98, "servers": 80, "services": 800}
LINEAGE = {"at": "PwC", "value": "1.9M", "label": "records mapped", "note": "as data lineage in a Neo4j graph"}
CONFIG_REVIEW = {"at": "UMD", "before": 600, "after": 40, "before_text": "10 min", "after_text": "40 sec", "saved": 93}
FAITHFULNESS = {"at": "UMD", "before": 0.83, "after": 0.91}
SECURITY = {"at": "BNY", "fixed": 60, "grade": "A+"}
DAILY = {"at": "BNY", "value": "2M", "note": "records a day, roughly, through Java and Spring Boot microservices",
         "stages": ["Kafka", "Spring Boot", "Oracle"]}
HERON = {"accuracy": "99.45%", "auc": "0.9998", "note": "validation accuracy, 35.7M-parameter dual-tower model",
         "url": "https://heron.v-ai.org/"}

# ---------------------------------------------------------------- icons
# "si:<slug>" from simpleicons.org, "mdi:<name>" from pictogrammers.com/library/mdi

# ---------------------------------------------------------------- get in touch (three per row)
SOCIALS = [  # (label, icon, url)
    ("Mail", "si:gmail", MAIL),
    ("LinkedIn", "mdi:linkedin", "https://linkedin.com/in/vishalrameshpatil"),
    ("Hugging Face", "si:huggingface", "https://huggingface.co/vishalpatil-18"),
    ("Medium", "si:medium", "https://medium.com/@vishalpatil18"),
    ("Hashnode", "si:hashnode", "https://vishalpatil.hashnode.dev/"),
    ("Monkeytype", "mdi:keyboard", "https://monkeytype.com/profile/VishalPatil"),
]
