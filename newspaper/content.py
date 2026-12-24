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
STATS_TOP = [  # two, after the live profile views and contributions
    ("8,000+", "Downloads", "ProBot and Throughspec on npm and PyPI", "https://github.com/VishalPatil18/throughspec"),
    ("2,000+", "ProBot users", "People who have used ProBot", "https://github.com/VishalPatil18/probot"),
]
STATS_BOTTOM = [  # three
    ("900+", "Tomato downloads", "Of the Mac native agent browser", "https://tomato.v-ai.org/"),
    ("3+", "Years of experience", "With Fortune 500s like BNY and PwC", "https://vishalpatil.vercel.app/experience"),
    ("10+", "Blogs and articles", "Sharing knowledge with the community", "https://vishalpatil.vercel.app/social"),
]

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
