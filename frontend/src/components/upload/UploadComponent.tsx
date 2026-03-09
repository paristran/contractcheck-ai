"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { motion, AnimatePresence } from "framer-motion";
import { Upload, FileText, X, CheckCircle2, AlertCircle } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";

interface UploadComponentProps {
  onUpload: (file: File) => Promise<void>;
  maxSize?: number; // in bytes
  accept?: Record<string, string[]>;
}

export function UploadComponent({
  onUpload,
  maxSize = 10 * 1024 * 1024, // 10MB default
  accept = {
    "application/pdf": [".pdf"],
  },
}: UploadComponentProps) {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
      setError(null);
      setSuccess(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive, isDragReject } =
    useDropzone({
      onDrop,
      maxSize,
      accept,
      multiple: false,
      onDropRejected: (fileRejections) => {
        const rejection = fileRejections[0];
        if (rejection.errors[0].code === "file-too-large") {
          setError("File is too large. Maximum size is 10MB.");
        } else if (rejection.errors[0].code === "file-invalid-type") {
          setError("Only PDF files are accepted.");
        } else {
          setError(rejection.errors[0].message);
        }
        setFile(null);
      },
    });

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setError(null);
    setProgress(0);

    // Simulate progress for better UX
    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 90) {
          clearInterval(progressInterval);
          return prev;
        }
        return prev + 10;
      });
    }, 200);

    try {
      await onUpload(file);
      setProgress(100);
      setSuccess(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
      clearInterval(progressInterval);
      setProgress(0);
    } finally {
      setUploading(false);
      clearInterval(progressInterval);
    }
  };

  const removeFile = () => {
    setFile(null);
    setProgress(0);
    setError(null);
    setSuccess(false);
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  return (
    <div className="w-full max-w-2xl mx-auto">
      <AnimatePresence mode="wait">
        {!file ? (
          <motion.div
            key="dropzone"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            transition={{ duration: 0.3 }}
          >
            <div
              {...getRootProps()}
              className={cn(
                "relative border-2 border-dashed rounded-3xl p-16 text-center cursor-pointer transition-all duration-300",
                "hover:border-primary/50 hover:bg-primary/5",
                isDragActive && "border-primary bg-primary/10 scale-[1.02]",
                isDragReject && "border-destructive bg-destructive/10",
                error && "border-destructive"
              )}
            >
              <input {...getInputProps()} />

              <motion.div
                animate={{
                  y: isDragActive ? -10 : 0,
                  scale: isDragActive ? 1.1 : 1,
                }}
                transition={{ type: "spring", stiffness: 300, damping: 20 }}
                className="flex flex-col items-center gap-6"
              >
                <div
                  className={cn(
                    "w-20 h-20 rounded-2xl flex items-center justify-center transition-colors",
                    isDragActive
                      ? "bg-primary text-primary-foreground"
                      : "bg-muted"
                  )}
                >
                  <Upload className="w-8 h-8" />
                </div>

                <div>
                  <p className="text-xl font-medium mb-2">
                    {isDragActive
                      ? "Drop your contract here"
                      : "Upload your Contract of Sale"}
                  </p>
                  <p className="text-muted-foreground">
                    Drag & drop or click to browse
                  </p>
                </div>

                <div className="flex items-center gap-4 text-sm text-muted-foreground">
                  <span className="flex items-center gap-1.5">
                    <FileText className="w-4 h-4" />
                    PDF format
                  </span>
                  <span>•</span>
                  <span>Max 10MB</span>
                </div>
              </motion.div>
            </div>
          </motion.div>
        ) : (
          <motion.div
            key="file"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <div className="border rounded-3xl p-8 bg-card">
              <div className="flex items-start justify-between mb-6">
                <div className="flex items-center gap-4">
                  <div
                    className={cn(
                      "w-14 h-14 rounded-xl flex items-center justify-center",
                      success ? "bg-emerald-100" : "bg-primary/10"
                    )}
                  >
                    {success ? (
                      <CheckCircle2 className="w-7 h-7 text-emerald-600" />
                    ) : (
                      <FileText className="w-7 h-7 text-primary" />
                    )}
                  </div>
                  <div>
                    <p className="font-medium text-lg">{file.name}</p>
                    <p className="text-muted-foreground">
                      {formatFileSize(file.size)}
                    </p>
                  </div>
                </div>

                {!uploading && (
                  <Button
                    variant="ghost"
                    size="icon"
                    onClick={removeFile}
                    className="text-muted-foreground hover:text-foreground"
                  >
                    <X className="w-5 h-5" />
                  </Button>
                )}
              </div>

              {(uploading || progress > 0) && (
                <div className="mb-6">
                  <Progress
                    value={progress}
                    className="h-2"
                    indicatorClassName={
                      success ? "bg-emerald-500" : "bg-primary"
                    }
                  />
                  <p className="text-sm text-muted-foreground mt-2">
                    {success ? "Upload complete!" : `Uploading... ${progress}%`}
                  </p>
                </div>
              )}

              {error && (
                <div className="flex items-center gap-2 text-destructive mb-6 p-4 bg-destructive/10 rounded-xl">
                  <AlertCircle className="w-5 h-5" />
                  <p>{error}</p>
                </div>
              )}

              {!uploading && !success && (
                <Button onClick={handleUpload} size="lg" className="w-full">
                  Analyze Contract
                </Button>
              )}

              {success && (
                <Button
                  variant="premium"
                  size="lg"
                  className="w-full"
                  onClick={() => {
                    // Navigate to processing page
                    window.location.href = "/processing";
                  }}
                >
                  Continue to Analysis
                </Button>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
