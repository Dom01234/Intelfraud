import csv
import random
import os

# Define patterns
scam_patterns = [
    "Dear candidate, you are selected for the job. Please pay a registration fee of $50 to proceed.",
    "Urgent hiring! No interview required. Salary $3000/month. Contact on WhatsApp +123456789.",
    "Part-time job from home. Earn $500 daily. Just pay a small training fee to get started.",
    "We have reviewed your resume and you are hired. Send $100 for your laptop security deposit, fully refundable.",
    "Immediate joining. Click this link to pay verification charges and start working.",
    "Data entry job. No experience needed. Registration fee applicable. Refundable after 1 month.",
    "Congratulations! You got the job at Amazon (Fake). Contact Mr. John on Telegram for offer letter.",
    "Work from home opportunity. Pay $30 for ID card generation.",
    "Direct joining without interview. Salary credited weekly. Security deposit required.",
    "Kindly deposit the background check fee of $40 to the given bank account to schedule your interview."
]

legit_patterns = [
    "Dear candidate, we would like to invite you for an interview at our office on Monday.",
    "We have reviewed your application and would like to schedule a technical round.",
    "Please send your updated resume and cover letter for the Software Engineer position.",
    "The hiring process involves 3 rounds of interviews. No fees are required at any stage.",
    "We are looking for a Python developer with 3 years of experience. Apply via our official website.",
    "Your profile matches our requirements. Can we have a quick phone screen tomorrow?",
    "Thank you for applying. We will get back to you after reviewing your assignment.",
    "Please find the attached job description. Let us know if you are interested.",
    "Our company does not ask for any payment during the recruitment process.",
    "Join our team as a Marketing Intern. Stipend provided based on performance."
]

def generate_message(is_scam=True):
    if is_scam:
        base = random.choice(scam_patterns)
        if random.random() > 0.5:
            base += " " + "Urgent!"
        if random.random() > 0.5:
            base += " " + "Contact immediately."
        return base
    else:
        base = random.choice(legit_patterns)
        if random.random() > 0.5:
            base += " " + "Regards, HR Team."
        return base

# Generate dataset
data = []
for _ in range(500):
    data.append([generate_message(is_scam=True), 1])
    data.append([generate_message(is_scam=False), 0])

random.shuffle(data)

# Ensure directory exists
os.makedirs("backend/data", exist_ok=True)

# Save
with open("backend/data/job_scams.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["text", "label"])
    writer.writerows(data)

print("Dataset generated at backend/data/job_scams.csv")
