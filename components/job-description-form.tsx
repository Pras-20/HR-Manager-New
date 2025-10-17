"use client";

import type React from "react";
import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useToast } from "@/hooks/use-toast";

interface JobDescriptionFormProps {
  onSuccess: () => void;
}

export function JobDescriptionForm({ onSuccess }: JobDescriptionFormProps) {
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [currentJD, setCurrentJD] = useState("");
  const [fetchError, setFetchError] = useState("");
  const { toast } = useToast();

  useEffect(() => {
    fetchCurrentJobDescription();
  }, []);

  const fetchCurrentJobDescription = async () => {
    try {
      setFetchError("");
      console.log(
        "[v0] Fetching job description from http://localhost:5000/api/jobs/1"
      );
      const response = await fetch("http://localhost:5000/api/jobs/1", {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
      });

      console.log("[v0] Response status:", response.status);

      if (response.ok) {
        const data = await response.json();
        console.log("[v0] Job data received:", data);
        setCurrentJD(data.jd_text || data.description || "");
      } else {
        console.log("[v0] Response not ok, status:", response.status);
        setFetchError("No job description set yet. Create one below.");
      }
    } catch (error) {
      console.error("[v0] Failed to fetch job description:", error);
      setFetchError(
        "Unable to connect to backend. Make sure the Flask server is running on port 5000."
      );
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!jobDescription.trim()) {
      toast({
        title: "Empty description",
        description: "Please enter a job description",
        variant: "destructive",
      });
      return;
    }

    setLoading(true);
    try {
      console.log(
        "[v0] Submitting job description to http://localhost:5000/api/post_job"
      );
      const response = await fetch("http://localhost:5000/api/post_job", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          title: "Job Position",
          description: jobDescription,
          jd_text: jobDescription,
          // hr_id: 1,
        }),
      });

      console.log("[v0] Response status:", response.status);
      const data = await response.json();
      console.log("[v0] Response data:", data);

      if (!response.ok) {
        throw new Error(data.error || "Failed to update job description");
      }

      toast({
        title: "Success!",
        description: "Job description updated successfully",
      });

      setCurrentJD(jobDescription);
      setJobDescription("");
      onSuccess();
    } catch (error) {
      console.error("[v0] Error:", error);
      toast({
        title: "Error",
        description:
          error instanceof Error
            ? error.message
            : "Failed to update job description. Make sure the backend is running.",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="rounded-2xl shadow-md">
      <CardHeader>
        <CardTitle>Job Description</CardTitle>
        <CardDescription>
          Enter or update the job description. This will be displayed to all
          applicants.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="jd-textarea">Current Job Description</Label>
            <div className="bg-muted p-4 rounded-lg min-h-24 max-h-32 overflow-y-auto border border-border">
              <p className="text-sm text-muted-foreground whitespace-pre-wrap">
                {currentJD || fetchError || "No job description set yet"}
              </p>
            </div>
          </div>

          <div className="space-y-2">
            <Label htmlFor="jd-textarea">Update Job Description</Label>
            <Textarea
              id="jd-textarea"
              placeholder="Enter the job description here..."
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              className="min-h-32 rounded-lg resize-none"
            />
          </div>

          <Button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg h-11 font-medium"
          >
            {loading ? "Updating..." : "Update Job Description"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
