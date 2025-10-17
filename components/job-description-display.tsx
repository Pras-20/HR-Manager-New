"use client";

import { useEffect, useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useToast } from "@/hooks/use-toast";
import { ScrollArea } from "@/components/ui/scroll-area";

interface JobDescription {
  id: number;
  title: string;
  description: string;
  jd_text: string | null;
}

export function JobDescriptionDisplay() {
  const [jobDescription, setJobDescription] = useState<JobDescription | null>(
    null
  );
  const [loading, setLoading] = useState(true);
  const { toast } = useToast();

  useEffect(() => {
    fetchJobDescription();
  }, []);

  const fetchJobDescription = async () => {
    try {
      setLoading(true);
      const response = await fetch("http://localhost:5000/api/jobs/1", {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
      });
      if (!response.ok) throw new Error("Failed to fetch job description");
      const data = await response.json();
      setJobDescription(data);
    } catch (error) {
      console.error("Failed to fetch job description:", error);
      toast({
        title: "Info",
        description: "No job description available yet",
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Card className="rounded-2xl shadow-md sticky top-4 h-fit">
        <CardContent className="pt-6">
          <p className="text-center text-muted-foreground text-sm">
            Loading job description...
          </p>
        </CardContent>
      </Card>
    );
  }

  if (!jobDescription) {
    return (
      <Card className="rounded-2xl shadow-md sticky top-4 h-fit">
        <CardHeader>
          <CardTitle className="text-lg">Job Description</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-center text-muted-foreground text-sm">
            No job description available yet
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="rounded-2xl shadow-md sticky top-4 h-fit">
      <CardHeader>
        <CardTitle className="text-lg">{jobDescription.title}</CardTitle>
        <CardDescription className="text-xs">Current Position</CardDescription>
      </CardHeader>
      <CardContent>
        <ScrollArea className="h-96">
          <div className="space-y-4 pr-4">
            {jobDescription.description && (
              <div>
                <p className="text-xs font-semibold text-foreground mb-2">
                  Description
                </p>
                <p className="text-xs text-muted-foreground whitespace-pre-wrap">
                  {jobDescription.description}
                </p>
              </div>
            )}

            {jobDescription.jd_text && (
              <div>
                <p className="text-xs font-semibold text-foreground mb-2">
                  Job Details
                </p>
                <p className="text-xs text-muted-foreground whitespace-pre-wrap">
                  {jobDescription.jd_text}
                </p>
              </div>
            )}
          </div>
        </ScrollArea>
      </CardContent>
    </Card>
  );
}
