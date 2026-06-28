"use client";

import { useCallback, useId, useRef, useState } from "react";

const ACCEPT =
  ".pdf,.docx,.txt,.png,.jpg,.jpeg,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain,image/png,image/jpeg";

interface FileDropzoneProps {
  file: File | null;
  onFile: (file: File | null) => void;
  disabled?: boolean;
}

/** Drag-and-drop + click-to-pick file input. */
export default function FileDropzone({
  file,
  onFile,
  disabled,
}: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const id = useId();

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      if (disabled) return;
      const dropped = e.dataTransfer.files?.[0];
      if (dropped) onFile(dropped);
    },
    [disabled, onFile]
  );

  return (
    <div>
      <label
        htmlFor={id}
        onDragOver={(e) => {
          e.preventDefault();
          if (!disabled) setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-6 py-12 text-center transition-colors ${
          dragging
            ? "border-accent bg-accent/5"
            : "border-border bg-panel/40 hover:bg-panel/70"
        } ${disabled ? "pointer-events-none opacity-60" : ""}`}
      >
        <span className="inline-flex h-12 w-12 items-center justify-center rounded-2xl border border-border bg-bg-soft text-accent">
          <UploadIcon />
        </span>
        {file ? (
          <>
            <p className="mt-4 text-[15px] font-semibold text-text">
              {file.name}
            </p>
            <p className="mt-1 text-xs text-text-faint">
              {(file.size / 1024).toFixed(0)} KB · click to replace
            </p>
          </>
        ) : (
          <>
            <p className="mt-4 text-[15px] font-medium text-text">
              Drag a contract here, or{" "}
              <span className="text-accent">browse files</span>
            </p>
            <p className="mt-1.5 text-xs text-text-faint">
              PDF, DOCX, TXT or images — it never leaves your laptop
            </p>
          </>
        )}
        <input
          id={id}
          ref={inputRef}
          type="file"
          accept={ACCEPT}
          disabled={disabled}
          className="sr-only"
          onChange={(e) => onFile(e.target.files?.[0] ?? null)}
        />
      </label>
      {file && !disabled && (
        <button
          type="button"
          onClick={() => {
            onFile(null);
            if (inputRef.current) inputRef.current.value = "";
          }}
          className="mt-3 text-xs font-medium text-text-faint transition-colors hover:text-text"
        >
          Remove file
        </button>
      )}
    </div>
  );
}

function UploadIcon() {
  return (
    <svg
      className="h-6 w-6"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M12 16V4M7 9l5-5 5 5" />
      <path d="M5 20h14" />
    </svg>
  );
}
