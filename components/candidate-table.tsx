"use client";

import { useEffect, useState } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CandidateModal } from "@/components/candidate-modal";
import { useToast } from "@/hooks/use-toast";

interface Candidate {
  id: number;
  name: string;
  email: string;
  job_id: number;
  status: string;
  current_round: number | null;
  match_score: number;
  resume_path: string;
}

interface Job {
  id: number;
  title: string;
}

export function CandidateTable() {
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCandidate, setSelectedCandidate] = useState<Candidate | null>(
    null
  );
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    fetchCandidates();
    fetchJobs();
  }, []);

  const fetchCandidates = async () => {
    try {
      setLoading(true);
      const response = await fetch("http://localhost:5000/api/candidates");
      if (!response.ok) throw new Error("Failed to fetch candidates");
      const data = await response.json();
      setCandidates(data.candidates || []);
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to load candidates",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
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

  const getJobTitle = (job_id: number) =>
    jobs.find((j) => j.id === job_id)?.title || `Job ${job_id}`;

  const handleRowClick = (candidate: Candidate) => {
    setSelectedCandidate(candidate);
    setIsModalOpen(true);
  };

  const handleCandidateUpdate = () => {
    fetchCandidates();
    setIsModalOpen(false);
  };

  const getStatusColor = (status: string) => {
    if (status.includes("Hired")) return "bg-green-100 text-green-800";
    if (status.includes("Rejected")) return "bg-red-100 text-red-800";
    if (status.includes("Shortlisted")) return "bg-blue-100 text-blue-800";
    return "bg-gray-100 text-gray-800";
  };

  if (loading) {
    return (
      <Card className="rounded-2xl shadow-md">
        <CardContent className="pt-6">
          <p className="text-center text-muted-foreground">
            Loading candidates...
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <>
      <Card className="rounded-2xl shadow-md">
        <CardHeader>
          <CardTitle>All Candidates</CardTitle>
          <CardDescription>
            Click on a candidate to view details and manage their application
          </CardDescription>
        </CardHeader>
        <CardContent>
          {candidates.length === 0 ? (
            <p className="text-center text-muted-foreground py-8">
              No candidates yet
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-3 px-4 font-semibold text-foreground">
                      Name
                    </th>
                    <th className="text-left py-3 px-4 font-semibold text-foreground">
                      Email
                    </th>
                    <th className="text-left py-3 px-4 font-semibold text-foreground">
                      Position
                    </th>
                    <th className="text-left py-3 px-4 font-semibold text-foreground">
                      Round
                    </th>
                    <th className="text-left py-3 px-4 font-semibold text-foreground">
                      Status
                    </th>
                    <th className="text-left py-3 px-4 font-semibold text-foreground">
                      Match
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {candidates.map((candidate) => (
                    <tr
                      key={candidate.id}
                      onClick={() => handleRowClick(candidate)}
                      className="border-b border-border hover:bg-muted/50 cursor-pointer transition-colors"
                    >
                      <td className="py-3 px-4 text-foreground">
                        {candidate.name}
                      </td>
                      <td className="py-3 px-4 text-muted-foreground text-sm">
                        {candidate.email}
                      </td>
                      <td className="py-3 px-4 text-foreground">
                        {getJobTitle(candidate.job_id)}
                      </td>
                      <td className="py-3 px-4 text-foreground">
                        {candidate.current_round
                          ? `Round ${candidate.current_round}`
                          : "-"}
                      </td>
                      <td className="py-3 px-4">
                        <Badge
                          className={`${getStatusColor(
                            candidate.status
                          )} rounded-full`}
                        >
                          {candidate.status}
                        </Badge>
                      </td>
                      <td className="py-3 px-4 text-foreground font-medium">
                        {(candidate.match_score * 100).toFixed(0)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>

      {selectedCandidate && (
        <CandidateModal
          candidate={selectedCandidate}
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          onUpdate={handleCandidateUpdate}
        />
      )}
    </>
  );
}
