"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { UploadComponent } from "@/components/upload/UploadComponent";
import { Header } from "@/components/shared/Header";
import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";

export default function UploadPage() {
  const router = useRouter();
  const [contractId, setContractId] = useState<string | null>(null);

  const handleUpload = async (file: File) => {
    try {
      const contract = await api.uploadContract(file);
      setContractId(contract.id);
    } catch (error) {
      console.error("Upload failed:", error);
      throw error;
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Header />

      <main className="flex-1 pt-32 pb-20">
        <div className="max-w-4xl mx-auto px-6">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-12"
          >
            <Link href="/">
              <Button variant="ghost" className="mb-6 group">
                <ArrowLeft className="w-4 h-4 mr-2 group-hover:-translate-x-1 transition-transform" />
                Back to Home
              </Button>
            </Link>

            <h1 className="mb-4">Upload Your Contract</h1>
            <p className="text-xl text-muted-foreground max-w-xl">
              Upload your Contract of Sale PDF and we&apos;ll analyze it for risks
              and unusual clauses.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <UploadComponent
              onUpload={handleUpload}
              maxSize={10 * 1024 * 1024}
            />
          </motion.div>

          {/* Info Section */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4 }}
            className="mt-16 grid md:grid-cols-3 gap-8"
          >
            {[
              {
                title: "Secure Upload",
                description:
                  "Your documents are encrypted and processed securely.",
              },
              {
                title: "All States",
                description:
                  "We support contracts from all Australian states and territories.",
              },
              {
                title: "Fast Analysis",
                description:
                  "Get your comprehensive report in under 5 minutes.",
              },
            ].map((item, index) => (
              <div
                key={item.title}
                className="p-6 rounded-2xl bg-muted/30 border"
              >
                <h3 className="font-semibold mb-2">{item.title}</h3>
                <p className="text-sm text-muted-foreground">
                  {item.description}
                </p>
              </div>
            ))}
          </motion.div>
        </div>
      </main>
    </div>
  );
}
