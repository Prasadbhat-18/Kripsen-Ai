"use client";

import { useCallback, useRef, useState } from "react";
import type { DragEventHandler, FormEvent } from "react";

import type { AnalyzeOptions, AnalyzeRequest, InputType } from "@/lib/types";

type InputPanelProps = {
  onSubmit: (payload: AnalyzeRequest, sourceFile: File | null) => Promise<void>;
  loading: boolean;
  loadingLabel?: string;
};

const DEFAULT_OPTIONS: AnalyzeOptions = {
  masking: true,
  strict_mode: true,
  log_focus: true
};

export function InputPanel({ onSubmit, loading, loadingLabel }: InputPanelProps) {
  const [inputType, setInputType] = useState<InputType>("log");
  const [content, setContent] = useState<string>("");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [options, setOptions] = useState<AnalyzeOptions>(DEFAULT_OPTIONS);
  const [dragging, setDragging] = useState<boolean>(false);
  const fileRef = useRef<HTMLInputElement | null>(null);

  const processFile = useCallback((file: File) => {
    const reader = new FileReader();
    reader.onload = () => {
      const text = typeof reader.result === "string" ? reader.result : "";
      setContent(text);
      setInputType("file");
      setSelectedFile(file);
    };
    reader.readAsText(file);
  }, []);

  const handleDrop: DragEventHandler<HTMLDivElement> = (event) => {
    event.preventDefault();
    setDragging(false);

    const file = event.dataTransfer.files?.[0];
    if (file) {
      processFile(file);
    }
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    await onSubmit(
      {
        input_type: inputType,
        content,
        options
      },
      selectedFile,
    );
  };

  return (
    <form className="panel input-panel" onSubmit={handleSubmit}>
      <div className="panel-header">
        <h2>Threat Input Console</h2>
        <p>Paste text, SQL, chat transcripts, or drop log files for analysis.</p>
      </div>

      <div className="field-group">
        <label htmlFor="input-type">Input Type</label>
        <select
          id="input-type"
          value={inputType}
          onChange={(event) => setInputType(event.target.value as InputType)}
        >
          <option value="text">Text</option>
          <option value="file">File</option>
          <option value="log">Log</option>
          <option value="sql">SQL</option>
          <option value="chat">Chat</option>
        </select>
      </div>

      <div
        className={`drop-zone ${dragging ? "dragging" : ""}`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        <p>Drag and drop logs or documents (.log, .txt, .sql, .json, .pdf, .doc, .docx)</p>
        <button
          type="button"
          className="ghost-button"
          onClick={() => fileRef.current?.click()}
        >
          Browse File
        </button>
        <input
          ref={fileRef}
          type="file"
          accept=".txt,.log,.sql,.json,.pdf,.doc,.docx"
          hidden
          onChange={(event) => {
            const file = event.target.files?.[0];
            if (file) {
              processFile(file);
            }
          }}
        />
        {selectedFile ? <p>Selected: {selectedFile.name}</p> : null}
      </div>

      <div className="field-group">
        <label htmlFor="content">Content</label>
        <textarea
          id="content"
          value={content}
          onChange={(event) => setContent(event.target.value)}
          rows={12}
          placeholder="Paste security-relevant content here..."
          required
        />
      </div>

      <div className="toggle-grid">
        <label>
          <input
            type="checkbox"
            checked={options.masking}
            onChange={(event) =>
              setOptions((current) => ({ ...current, masking: event.target.checked }))
            }
          />
          Mask sensitive values
        </label>

        <label>
          <input
            type="checkbox"
            checked={options.strict_mode}
            onChange={(event) =>
              setOptions((current) => ({ ...current, strict_mode: event.target.checked }))
            }
          />
          Strict risk escalation
        </label>

        <label>
          <input
            type="checkbox"
            checked={options.log_focus}
            onChange={(event) =>
              setOptions((current) => ({ ...current, log_focus: event.target.checked }))
            }
          />
          Log anomaly focus
        </label>
      </div>

      <button type="submit" className="primary-button" disabled={loading || !content.trim()}>
        {loading ? (loadingLabel || "Analyzing...") : "Analyze Content"}
      </button>
    </form>
  );
}
