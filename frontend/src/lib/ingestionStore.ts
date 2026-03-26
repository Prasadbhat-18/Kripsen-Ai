import { addDoc, collection, serverTimestamp } from "firebase/firestore";
import { getDownloadURL, ref, uploadBytes } from "firebase/storage";

import { firestoreDb, firebaseStorage } from "@/lib/firebase";
import type { AnalyzeRequest } from "@/lib/types";

const MAX_FILE_SIZE = 10 * 1024 * 1024;
const ALLOWED_EXTENSIONS = [".log", ".txt", ".sql", ".json", ".pdf", ".doc", ".docx"];

function hasAllowedExtension(fileName: string): boolean {
  const lower = fileName.toLowerCase();
  return ALLOWED_EXTENSIONS.some((ext) => lower.endsWith(ext));
}

function sanitizeFileName(name: string): string {
  return name.replace(/[^a-zA-Z0-9._-]/g, "_");
}

async function sha256FromText(content: string): Promise<string> {
  const encoder = new TextEncoder();
  const digest = await crypto.subtle.digest("SHA-256", encoder.encode(content));
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

async function sha256FromFile(file: File): Promise<string> {
  const buffer = await file.arrayBuffer();
  const digest = await crypto.subtle.digest("SHA-256", buffer);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

export async function persistSubmission(
  uid: string,
  payload: AnalyzeRequest,
  sourceFile: File | null,
): Promise<void> {
  const now = Date.now();
  let storagePath: string | null = null;
  let downloadUrl: string | null = null;
  let fileHash: string | null = null;

  if (sourceFile) {
    if (!hasAllowedExtension(sourceFile.name)) {
      throw new Error("Unsupported file type. Use log, txt, sql, json, pdf, doc, or docx.");
    }

    if (sourceFile.size > MAX_FILE_SIZE) {
      throw new Error("File exceeds 10MB limit. Upload a smaller file.");
    }

    fileHash = await sha256FromFile(sourceFile);
    storagePath = `secure_ingestions/${uid}/${now}_${sanitizeFileName(sourceFile.name)}`;
    const objectRef = ref(firebaseStorage, storagePath);

    await uploadBytes(objectRef, sourceFile, {
      contentType: sourceFile.type || "application/octet-stream",
      customMetadata: {
        uid,
        source: "krypsen-ai",
        sha256: fileHash,
      },
    });

    try {
      downloadUrl = await getDownloadURL(objectRef);
    } catch {
      downloadUrl = null;
    }
  }

  const contentHash = await sha256FromText(payload.content);

  await addDoc(collection(firestoreDb, "secureSubmissions"), {
    uid,
    inputType: payload.input_type,
    options: payload.options,
    content: payload.content,
    contentHash,
    contentLength: payload.content.length,
    file: sourceFile
      ? {
          name: sourceFile.name,
          size: sourceFile.size,
          mimeType: sourceFile.type || null,
          sha256: fileHash,
          storagePath,
          downloadUrl,
        }
      : null,
    createdAt: serverTimestamp(),
  });
}
