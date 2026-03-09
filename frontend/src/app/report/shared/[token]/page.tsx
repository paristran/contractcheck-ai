import { Metadata } from "next";
import { notFound } from "next/navigation";
import SharedReportClient from "./client";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Generate SEO metadata for the shared report
export async function generateMetadata({
  params,
}: {
  params: { token: string };
}): Promise<Metadata> {
  try {
    const response = await fetch(
      `${API_URL}/api/v1/reports/shared/${params.token}`,
      {
        next: { revalidate: 3600 }, // Cache for 1 hour
      }
    );

    if (!response.ok) {
      return {
        title: "Report Not Found - ContractCheck AI",
      };
    }

    const report = await response.json();

    // Truncate summary for meta description
    const metaDescription = report.summary?.substring(0, 160) || 
      "Shared property contract analysis report";

    return {
      title: `${report.property_address} - Shared Report | ContractCheck AI`,
      description: metaDescription,
      keywords: [
        "property contract",
        "contract analysis",
        report.property_address,
        "risk assessment",
        "conveyancing",
        "Australia",
      ],
      openGraph: {
        title: `${report.property_address} - Contract Analysis`,
        description: `Risk Score: ${report.risk_score}/100. ${metaDescription}`,
        type: "website",
        locale: "en_AU",
        siteName: "ContractCheck AI",
      },
      twitter: {
        card: "summary_large_image",
        title: `${report.property_address} - Contract Analysis`,
        description: `Risk Score: ${report.risk_score}/100`,
      },
      alternates: {
        canonical: `https://contractcheck.ai/report/shared/${params.token}`,
      },
      robots: {
        index: true,
        follow: true,
      },
    };
  } catch (error) {
    return {
      title: "Shared Report | ContractCheck AI",
    };
  }
}

// Server Component - handles SEO and initial data fetch
export default async function SharedReportPage({
  params,
}: {
  params: { token: string };
}) {
  let report = null;
  let error = null;

  try {
    const response = await fetch(
      `${API_URL}/api/v1/reports/shared/${params.token}`,
      {
        next: { revalidate: 3600 }, // Cache for 1 hour
      }
    );

    if (!response.ok) {
      if (response.status === 404) {
        notFound();
      }
      error = "Unable to load report";
    } else {
      report = await response.json();
    }
  } catch (e) {
    error = "Failed to connect to server";
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-semibold mb-4">Error Loading Report</h1>
          <p className="text-muted-foreground">{error}</p>
        </div>
      </div>
    );
  }

  if (!report) {
    notFound();
  }

  // Generate JSON-LD structured data for SEO
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Report",
    name: `Property Contract Analysis - ${report.property_address}`,
    description: report.summary,
    datePublished: report.created_at,
    author: {
      "@type": "Organization",
      name: "ContractCheck AI",
      url: "https://contractcheck.ai",
    },
    publisher: {
      "@type": "Organization",
      name: "ContractCheck AI",
      url: "https://contractcheck.ai",
    },
  };

  return (
    <>
      {/* JSON-LD Structured Data for SEO */}
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />
      
      <SharedReportClient report={report} />
    </>
  );
}
