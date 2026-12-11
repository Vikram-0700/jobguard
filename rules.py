"""Rule-based red flag checks. These run next to the trained model so every
warning can point to the exact words in the posting."""
import re
from dataclasses import dataclass

FREE_MAIL = {"gmail.com", "yahoo.com", "yahoo.in", "outlook.com", "hotmail.com",
             "rediffmail.com", "proton.me", "protonmail.com", "ymail.com"}
BIG_COMPANIES = r"\b(tcs|infosys|wipro|google|amazon|microsoft|flipkart|accenture|deloitte|cognizant|hcl|capgemini|zomato|swiggy|paytm|meta|ibm|oracle)\b"

@dataclass
class Flag:
    code: str
    title: str
    weight: int
    why: str
    evidence: str = ""

RULES = [
    ("upfront_fee", "Asks you to pay money", 35,
     r"((registration|security|training|processing|refundable|kit|laptop|id card|verification|joining|interview)\s*(fee|fees|deposit|charges?|amount))|((pay|deposit|transfer|send)\s*(rs\.?|₹|inr)\s*\d{3,})",
     "A real employer never charges you to get a job or internship."),
    ("messaging_only", "Contact only through WhatsApp / Telegram", 20,
     r"(whatsapp|telegram|signal)\b.{0,40}(\+?\d[\d\s-]{8,}|link|group|channel|dm)|(dm|message|text)\s+(us|me)\s+(on|at)|(contact|reach|message|text)\s+(us|me)?\s*(on|via|through)\s*(whatsapp|telegram)",
     "Genuine recruiters use official company email or portals, not only chat apps."),
    ("sensitive_docs", "Asks for sensitive documents or bank details early", 25,
     r"(send|share|submit|upload).{0,30}(aadhaar|aadhar|pan card|bank (account|details)|passbook|cvv|otp|atm|passport)",
     "Documents like Aadhaar or bank details are only needed after a verified offer."),
    ("unrealistic_pay", "Pay is too high for the work", 25,
     r"(earn|income|salary|stipend|get).{0,25}(₹|rs\.?|inr)\s*(\d{1,3}(,\d{3})+|\d{4,6}).{0,15}(per|/|a)\s*(day|week|daily|weekly)|(₹|rs\.?)\s*\d+\s*(lakhs?|lpa).{0,30}(no experience|freshers?|part.?time|work from home)|no experience.{0,60}(₹|rs\.?)\s*(\d{1,3}(,\d{3})+|\d{4,6})",
     "Very high pay for easy work or no experience is a classic scam sign."),
    ("no_interview", "No interview, instant selection", 20,
     r"no interview|without (any )?interview|direct(ly)? (selected|joining)|instant (offer|joining|selection)|selected without",
     "Real hiring has a screening step."),
    ("guaranteed", "Guaranteed job or income", 15,
     r"guaranteed (job|income|placement|salary)|100%\s*(placement|job)",
     "Nobody can honestly guarantee a job or income."),
    ("urgency", "Pressure to act quickly", 10,
     r"(apply|register|join|pay).{0,25}(within|in)\s*(24|12|2)\s*(hours|hrs)|limited (seats|slots|vacancies)|last chance|hurry|today only",
     "Scammers rush you so you do not check anything."),
    ("vague_tasks", "Vague easy tasks like typing, liking, reviewing", 15,
     r"(copy\s*paste|like and (share|subscribe)|rate and review|review products|typing (work|job)|simple tasks?|form filling).{0,60}(₹|rs\.?|earn|income|salary)",
     "Easy online tasks with big payouts are not real jobs."),
    ("mlm", "Looks like a pyramid / referral scheme", 25,
     r"refer (and|&) earn|downline|network marketing|build your (own )?team|recruit (members|people)|join (our )?team and earn",
     "Earning by recruiting others is a pyramid scheme, not a job."),
    ("crypto_task", "Crypto wallet or prepaid task scheme", 25,
     r"usdt|crypto wallet|binance|prepaid task|task commission|recharge (your )?(account|wallet)",
     "These schemes ask you to put in money before you can withdraw earnings."),
]

def run_rules(text: str, email: str = ""):
    flags = []
    t = text or ""
    for code, title, weight, pattern, why in RULES:
        m = re.search(pattern, t, flags=re.I | re.S)
        if m:
            flags.append(Flag(code, title, weight, why, m.group(0).strip()[:90]))

    emails = re.findall(r"[\w.+-]+@([\w-]+\.[\w.-]+)", t + " " + (email or ""))
    free = [d.lower().rstrip('.') for d in emails if d.lower().rstrip('.') in FREE_MAIL]
    if free:
        claims_big = re.search(BIG_COMPANIES, t, flags=re.I)
        if claims_big:
            flags.append(Flag("impersonation", "Big company name but a free email address", 30,
                              "Big companies use their own email domain, not Gmail or Yahoo.",
                              f"{claims_big.group(0)} + @{free[0]}"))
        else:
            flags.append(Flag("free_email", "Recruiter uses a free email address", 15,
                              "Genuine companies usually email from their own domain.", f"@{free[0]}"))

    if len(re.findall(r"!{2,}", t)) >= 2 or len(re.findall(r"\b[A-Z]{5,}\b", t)) >= 6:
        flags.append(Flag("shouting", "Too many capitals / exclamation marks", 5,
                          "Scam posts are often written to shout.", ""))

    score = min(100, sum(f.weight for f in flags))
    return score, flags

def level(score: int) -> str:
    return "Low" if score < 25 else "Medium" if score < 55 else "High"
