export interface JobSummary {
  id: number;
  title: string;
  created_at: string;
  resume_count: number;
}

export interface JobDetail {
  id: number;
  title: string;
  description: string;
  created_at: string;
}

export interface ResumeSummary {
  id: number;
  candidate_name: string;
  filename: string;
  vector_similarity: number | null;
  semantic_score: number | null;
  match_score: number | null;
  rationale: string | null;
  matched_skills: string[] | null;
  missing_skills: string[] | null;
  created_at: string;
}

export interface ResumeDetail extends ResumeSummary {
  job_id: number;
  resume_text: string;
}

export interface UploadResumesResponse {
  uploaded: number;
  scored: ResumeSummary[];
}
