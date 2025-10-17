"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { useToast } from "@/hooks/use-toast";
import { ScrollArea } from "@/components/ui/scroll-area";

interface Round {
  id: number;
  round_number: number;
  round_type?: string;
  scheduled_time?: string;
  meeting_link?: string;
  questions?: string[];
}

interface Job {
  id: number;
  title: string;
}

interface Candidate {
  id: number;
  name: string;
  email: string;
  job_id: number;
  status: string;
  current_round: number | null;
  match_score: number;
  resume_path: string;
  description?: string;
  fit?: string;
  total_rounds?: number;
}

interface CandidateModalProps {
  candidate: Candidate;
  isOpen: boolean;
  onClose: () => void;
  onUpdate: () => void;
}

export function CandidateModal({
  candidate,
  isOpen,
  onClose,
  onUpdate,
}: CandidateModalProps) {
  const [loading, setLoading] = useState(false);
  const [rounds, setRounds] = useState<Round[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [showRoundsDropdown, setShowRoundsDropdown] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    if (isOpen) {
      fetchRounds();
      fetchJobs();
    }
  }, [isOpen, candidate.job_id]);
  const [candidateData, setCandidateData] = useState<Candidate>(candidate);
  useEffect(() => {
    if (isOpen) {
      fetchRounds();
      fetchJobs();
      fetchCandidateDetails();
    }
  }, [isOpen, candidate.id, candidate.job_id]);
  const fetchCandidateDetails = async () => {
    try {
      const response = await fetch(
        `http://localhost:5000/api/candidates/${candidate.id}`
      );
      if (!response.ok) throw new Error("Failed to fetch candidate details");
      const data = await response.json();
      setCandidateData(data.candidate); // stored analysis (match_score, description, fit) included
    } catch (error) {
      console.error(error);
      setCandidateData(candidate); // fallback to initial prop
    }
  };

  const fetchRounds = async () => {
    try {
      const response = await fetch(
        `http://localhost:5000/api/rounds/${candidate.job_id}`
      );
      if (response.ok) {
        const data = await response.json();
        setRounds(data.rounds || []);
      }
    } catch (error) {
      console.error("Failed to fetch rounds:", error);
    }
  };

  const fetchJobs = async () => {
    try {
      const response = await fetch("http://localhost:5000/api/jobs");
      if (response.ok) {
        const data = await response.json();
        setJobs(data.jobs || []);
      }
    } catch (error) {
      console.error("Failed to fetch jobs:", error);
    }
  };

  const jobTitle =
    jobs.find((j) => j.id === candidate.job_id)?.title ||
    `Job ${candidate.job_id}`;

  const handleSetRounds = async (totalRounds: number) => {
    setLoading(true);
    try {
      const response = await fetch(
        `http://localhost:5000/api/candidates/${candidate.id}/set_rounds`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ total_rounds: totalRounds }),
        }
      );

      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Failed to set rounds");

      toast({
        title: "Success",
        description: `Set ${totalRounds} interview rounds for candidate`,
      });

      setShowRoundsDropdown(false);
      onUpdate();
    } catch (error) {
      toast({
        title: "Error",
        description:
          error instanceof Error ? error.message : "Failed to set rounds",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  const handleAction = async (action: "select" | "reject" | "hire") => {
    setLoading(true);
    try {
      const nextRound = candidate.current_round
        ? candidate.current_round + 1
        : 1;

      const response = await fetch(
        `http://localhost:5000/api/update_candidate/${candidate.id}`,
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            action,
            next_round: action === "select" ? nextRound : undefined,
          }),
        }
      );

      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Action failed");

      toast({ title: "Success", description: data.message });
      onUpdate();
    } catch (error) {
      toast({
        title: "Error",
        description: error instanceof Error ? error.message : "Action failed",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status: string) => {
    if (status.includes("Hired")) return "🟢";
    if (status.includes("Rejected")) return "🔴";
    return "🟡";
  };

  const currentRoundData = candidate.current_round
    ? rounds.find((r) => r.round_number === candidate.current_round)
    : null;

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50 overflow-y-auto">
      <Card className="w-full max-w-3xl rounded-2xl shadow-lg my-8">
        <CardHeader>
          <div className="flex items-start justify-between">
            <div>
              <CardTitle className="text-2xl">{candidateData.name}</CardTitle>
              <CardDescription>{candidateData.email}</CardDescription>
            </div>
            <button
              onClick={onClose}
              className="text-muted-foreground hover:text-foreground text-2xl"
            >
              ×
            </button>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-muted-foreground">Position</p>
              <p className="font-medium">{jobTitle}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Current Round</p>
              <p className="font-medium">
                {candidateData.current_round
                  ? `Round ${candidateData.current_round}`
                  : "Not started"}
              </p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Match Score</p>
              <p className="font-medium text-lg text-primary">
                {(candidateData.match_score * 100).toFixed(1)}%
              </p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">Status</p>
              <div className="flex items-center gap-2 mt-1">
                <span>{getStatusIcon(candidateData.status)}</span>
                <Badge className="rounded-full">{candidateData.status}</Badge>
              </div>
            </div>
          </div>

          {candidateData.description && (
            <div className="border-t border-border pt-4">
              <p className="text-sm font-semibold text-foreground mb-2">
                Candidate Description
              </p>
              <p className="text-sm text-muted-foreground leading-relaxed">
                {candidateData.description}
              </p>
            </div>
          )}

          {currentRoundData && (
            <div className="border-t border-border pt-4">
              <p className="text-sm font-semibold text-foreground mb-3">
                Round {candidateData.current_round} Questions
              </p>
              <ScrollArea className="h-40">
                <ul className="space-y-3 pr-4">
                  {currentRoundData.questions &&
                  currentRoundData.questions.length > 0 ? (
                    currentRoundData.questions.map((question, idx) => (
                      <li
                        key={idx}
                        className="text-sm text-muted-foreground flex items-start gap-3"
                      >
                        <span className="text-primary font-semibold flex-shrink-0">
                          {idx + 1}.
                        </span>
                        <span className="leading-relaxed">{question}</span>
                      </li>
                    ))
                  ) : (
                    <p className="text-sm text-muted-foreground">
                      No questions for this round yet
                    </p>
                  )}
                </ul>
              </ScrollArea>
            </div>
          )}

          <div>
            <p className="text-sm text-muted-foreground mb-2">Resume</p>
            <a
              href={`http://localhost:5000/download/${candidate.resume_path}`}
              target="_blank"
              rel="noopener noreferrer"
              className="text-primary hover:underline font-medium text-sm"
            >
              Download Resume
            </a>
          </div>

          {!candidate.total_rounds && (
            <div className="border-t border-border pt-4">
              <div className="relative">
                <Button
                  onClick={() => setShowRoundsDropdown(!showRoundsDropdown)}
                  variant="outline"
                  className="w-full rounded-lg"
                  disabled={loading}
                >
                  Add Interview Rounds
                </Button>
                {showRoundsDropdown && (
                  <div className="absolute top-full left-0 right-0 mt-2 bg-background border border-border rounded-lg shadow-lg z-10">
                    <ScrollArea className="h-40">
                      <div className="p-2 space-y-1">
                        {[1, 2, 3, 4, 5].map((roundCount) => (
                          <button
                            key={roundCount}
                            onClick={() => handleSetRounds(roundCount)}
                            disabled={loading}
                            className="w-full text-left px-3 py-2 rounded hover:bg-accent text-sm font-medium transition-colors"
                          >
                            {roundCount} Round{roundCount > 1 ? "s" : ""}
                          </button>
                        ))}
                      </div>
                    </ScrollArea>
                  </div>
                )}
              </div>
            </div>
          )}

          <div className="border-t border-border pt-6">
            <p className="text-sm font-semibold text-foreground mb-4">
              Actions
            </p>
            <div className="flex gap-3">
              <Button
                onClick={() => handleAction("select")}
                disabled={loading || !candidate.total_rounds}
                className="flex-1 rounded-lg"
              >
                Advance to Next Round
              </Button>
              <Button
                onClick={() => handleAction("reject")}
                disabled={loading}
                variant="destructive"
                className="flex-1 rounded-lg"
              >
                Reject
              </Button>
              <Button
                onClick={() => handleAction("hire")}
                disabled={loading}
                variant="default"
                className="flex-1 rounded-lg bg-green-600 hover:bg-green-700"
              >
                Hire
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
