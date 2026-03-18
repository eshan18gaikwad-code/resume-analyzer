import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

def get_ai_summary(resume_text, job_description, score, matched, missing):
    try:
        client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
        
        prompt = f"""
        You are an expert HR recruiter. Analyze this resume against the job description.

        JOB DESCRIPTION:
        {job_description[:500]}

        RESUME:
        {resume_text[:500]}

        MATCH SCORE: {score}%
        MATCHED SKILLS: {', '.join(matched) if matched else 'None'}
        MISSING SKILLS: {', '.join(missing) if missing else 'None'}

        Give me:
        1. A 3 line candidate summary
        2. Their strongest point
        3. Their biggest weakness
        4. Should they be shortlisted? Yes or No and why
        5. Two suggested interview questions
        """

        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
        )

        return chat_completion.choices[0].message.content

    except Exception as e:
        return f"ERROR DETAILS: {str(e)}"