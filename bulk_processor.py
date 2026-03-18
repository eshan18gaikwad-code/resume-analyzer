import pandas as pd
from extractor import extract_text_from_pdf
from matcher import match_resume_to_job

def process_bulk_resumes(uploaded_files, job_description):
    results = []

    for uploaded_file in uploaded_files:
        try:
            resume_text = extract_text_from_pdf(uploaded_file)
            score, matched, missing = match_resume_to_job(resume_text, job_description)
            results.append({
                "Candidate": uploaded_file.name.replace(".pdf", ""),
                "Match Score (%)": float(score),
                "Matched Skills": ", ".join(matched) if matched else "None",
                "Missing Skills": ", ".join(missing) if missing else "None",
                "Total Matched": len(matched),
                "Total Missing": len(missing)
            })
        except Exception as e:
            results.append({
                "Candidate": uploaded_file.name.replace(".pdf", ""),
                "Match Score (%)": 0.0,
                "Matched Skills": "Error reading file",
                "Missing Skills": "Error reading file",
                "Total Matched": 0,
                "Total Missing": 0
            })

    df = pd.DataFrame(results)
    df = df.sort_values("Match Score (%)", ascending=False).reset_index(drop=True)
    df.index += 1
    return df

def process_csv_excel(uploaded_file, job_description):
    results = []

    try:
        # Read CSV or Excel
        if uploaded_file.name.endswith(".csv"):
            df_input = pd.read_csv(uploaded_file)
        else:
            df_input = pd.read_excel(uploaded_file)

        # Find the resume text column automatically
        text_column = None
        possible_columns = ["resume", "Resume", "text", "Text","content", "Content", "resume_text", "ResumeText", "CV", "cv"]
        
        for col in possible_columns:
            if col in df_input.columns:
                text_column = col
                break

        # If no known column found, use first text column
        if not text_column:
            for col in df_input.columns:
                if df_input[col].dtype == object:
                    text_column = col
                    break

        if not text_column:
            return pd.DataFrame([{
                "Candidate": "Error",
                "Match Score (%)": 0.0,
                "Matched Skills": "No text column found",
                "Missing Skills": "No text column found",
                "Total Matched": 0,
                "Total Missing": 0
            }])

        # Find name column if exists
        name_column = None
        name_columns = ["name", "Name", "candidate", "Candidate", "candidate_name", "CandidateName"]
        for col in name_columns:
            if col in df_input.columns:
                name_column = col
                break

        # Process each row
        for idx, row in df_input.iterrows():
            try:
                resume_text = str(row[text_column])
                
                # Get candidate name
                if name_column:
                    candidate_name = str(row[name_column])
                else:
                    candidate_name = f"Candidate {idx + 1}"

                score, matched, missing = match_resume_to_job(
                    resume_text, job_description
                )

                results.append({
                    "Candidate": candidate_name,
                    "Match Score (%)": float(score),
                    "Matched Skills": ", ".join(matched) if matched else "None",
                    "Missing Skills": ", ".join(missing) if missing else "None",
                    "Total Matched": len(matched),
                    "Total Missing": len(missing)
                })

            except Exception as e:
                results.append({
                    "Candidate": f"Candidate {idx + 1}",
                    "Match Score (%)": 0.0,
                    "Matched Skills": "Error",
                    "Missing Skills": "Error",
                    "Total Matched": 0,
                    "Total Missing": 0
                })

    except Exception as e:
        return pd.DataFrame([{
            "Candidate": "Error reading file",
            "Match Score (%)": 0.0,
            "Matched Skills": str(e),
            "Missing Skills": str(e),
            "Total Matched": 0,
            "Total Missing": 0
        }])

    df = pd.DataFrame(results)
    df = df.sort_values("Match Score (%)", ascending=False).reset_index(drop=True)
    df.index += 1
    return df

def filter_top_candidates(df, percent):
    top_n = max(1, int(len(df) * percent / 100))
    return df.head(top_n)