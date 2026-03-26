export type InputType = "text" | "file" | "log" | "sql" | "chat";

export type AnalyzeOptions = {
  masking: boolean;
  strict_mode: boolean;
  log_focus: boolean;
};

export type AnalyzeRequest = {
  input_type: InputType;
  content: string;
  options: AnalyzeOptions;
};

export type Severity = "Low" | "Medium" | "High" | "Critical";

export type DetectedItem = {
  category: string;
  match: string;
  severity: Severity;
  line?: number | null;
  confidence: number;
  details?: string | null;
};

export type AnalyzeResponse = {
  overview: string;
  detected_items: DetectedItem[];
  risk_score: number;
  severity: Severity;
  recommended_action: string;
  insights: string[];
  policy: {
    masked: boolean;
    blocked: boolean;
    reason: string;
  };
};
