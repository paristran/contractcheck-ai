"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useRouter } from "next/navigation";
import { FileSearch, Loader2, CheckCircle2, AlertCircle } from "lucide-react";
import { Header } from "@/components/shared/Header";
import { Progress } from "@/components/ui/progress";

const analysisSteps = [
  { id: 1, label: "Parsing document structure", duration: 2000 },
  { id: 2, label: "Extracting contract details", duration: 3000 },
  { id: 3, label: "Identifying key clauses", duration: 4000 },
  { id: 4, label: "Analyzing potential risks", duration: 5000 },
  { id: 5, label: "Generating risk score", duration: 3000 },
  { id: 6, label: "Creating plain English summary", duration: 2000 },
];

export default function ProcessingPage() {
  const router = useRouter();
  const [currentStep, setCurrentStep] = useState(0);
  const [progress, setProgress] = useState(0);
  const [isComplete, setIsComplete] = useState(false);

  useEffect(() => {
    let totalElapsed = 0;
    const totalDuration = analysisSteps.reduce((sum, step) => sum + step.duration, 0);

    const runSteps = async () => {
      for (let i = 0; i < analysisSteps.length; i++) {
        setCurrentStep(i);
        const stepDuration = analysisSteps[i].duration;

        // Animate progress for this step
        const startProgress = (totalElapsed / totalDuration) * 100;
        const endProgress = ((totalElapsed + stepDuration) / totalDuration) * 100;
        const progressIncrement = (endProgress - startProgress) / (stepDuration / 50);

        await new Promise<void>((resolve) => {
          const interval = setInterval(() => {
            setProgress((prev) => {
              const next = prev + progressIncrement;
              if (next >= endProgress) {
                clearInterval(interval);
                return endProgress;
              }
              return next;
            });
          }, 50);

          setTimeout(() => {
            clearInterval(interval);
            setProgress(endProgress);
            resolve();
          }, stepDuration);
        });

        totalElapsed += stepDuration;
      }

      setIsComplete(true);
      setTimeout(() => {
        router.push("/report");
      }, 2000);
    };

    runSteps();
  }, [router]);

  return (
    <div className="min-h-screen flex flex-col bg-gradient-to-b from-background via-primary/5 to-background">
      <Header />

      <main className="flex-1 flex items-center justify-center px-6 py-20">
        <div className="w-full max-w-xl">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="text-center mb-12"
          >
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: "spring", stiffness: 200, delay: 0.2 }}
              className="w-24 h-24 rounded-3xl bg-primary/10 flex items-center justify-center mx-auto mb-8"
            >
              <AnimatePresence mode="wait">
                {isComplete ? (
                  <motion.div
                    key="complete"
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    exit={{ scale: 0 }}
                  >
                    <CheckCircle2 className="w-12 h-12 text-emerald-500" />
                  </motion.div>
                ) : (
                  <motion.div
                    key="loading"
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    exit={{ scale: 0 }}
                  >
                    <FileSearch className="w-12 h-12 text-primary" />
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>

            <h1 className="text-3xl font-semibold mb-4">
              {isComplete ? "Analysis Complete!" : "AI is reviewing your contract…"}
            </h1>

            <p className="text-muted-foreground">
              {isComplete
                ? "Redirecting to your report..."
                : "Our AI is carefully analyzing every clause and term."}
            </p>
          </motion.div>

          {/* Progress Section */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="bg-card rounded-3xl border p-8 shadow-lg"
          >
            {/* Progress Bar */}
            <div className="mb-8">
              <div className="flex justify-between text-sm mb-2">
                <span className="text-muted-foreground">Progress</span>
                <span className="font-medium">{Math.round(progress)}%</span>
              </div>
              <Progress value={progress} className="h-2" />
            </div>

            {/* Steps */}
            <div className="space-y-4">
              {analysisSteps.map((step, index) => {
                const isActive = index === currentStep;
                const isDone = index < currentStep || isComplete;

                return (
                  <motion.div
                    key={step.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className={`flex items-center gap-4 p-4 rounded-xl transition-colors ${
                      isActive
                        ? "bg-primary/10 border border-primary/20"
                        : isDone
                        ? "bg-emerald-50 dark:bg-emerald-950/20"
                        : "bg-muted/50"
                    }`}
                  >
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                        isActive
                          ? "bg-primary text-primary-foreground"
                          : isDone
                          ? "bg-emerald-500 text-white"
                          : "bg-muted"
                      }`}
                    >
                      {isDone ? (
                        <CheckCircle2 className="w-4 h-4" />
                      ) : isActive ? (
                        <Loader2 className="w-4 h-4 animate-spin" />
                      ) : (
                        <span className="text-sm font-medium">{index + 1}</span>
                      )}
                    </div>

                    <span
                      className={`font-medium ${
                        isActive ? "text-foreground" : "text-muted-foreground"
                      }`}
                    >
                      {step.label}
                    </span>
                  </motion.div>
                );
              })}
            </div>
          </motion.div>

          {/* Animated background elements */}
          <div className="relative mt-12">
            <motion.div
              animate={{
                scale: [1, 1.2, 1],
                opacity: [0.3, 0.5, 0.3],
              }}
              transition={{
                duration: 2,
                repeat: Infinity,
                ease: "easeInOut",
              }}
              className="absolute inset-0 flex justify-center"
            >
              <div className="w-64 h-64 rounded-full bg-primary/5 blur-3xl" />
            </motion.div>
          </div>
        </div>
      </main>
    </div>
  );
}
