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
import { Input } from "@/components/ui/input";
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

interface InterviewRoundsSidebarProps {
  onRoundsUpdated: () => void;
}

export function InterviewRoundsSidebar({
  onRoundsUpdated,
}: InterviewRoundsSidebarProps) {
  const [rounds, setRounds] = useState<Round[]>([]);
  const [newRoundData, setNewRoundData] = useState({
    round_type: "Technical Interview",
    scheduled_time: "",
    meeting_link: "",
    questions: [""],
  });
  const [loading, setLoading] = useState(false);
  const [expandedRound, setExpandedRound] = useState<number | null>(null);
  const { toast } = useToast();

  useEffect(() => {
    fetchRounds();
  }, []);

  const fetchRounds = async () => {
    try {
      const response = await fetch("http://localhost:5000/api/rounds/1", {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
      });

      if (response.ok) {
        const data = await response.json();
        setRounds(data.rounds || []);
      }
    } catch (error) {
      console.error("Failed to fetch rounds:", error);
    }
  };

  const handleAddQuestion = () => {
    setNewRoundData({
      ...newRoundData,
      questions: [...newRoundData.questions, ""],
    });
  };

  const handleRemoveQuestion = (index: number) => {
    setNewRoundData({
      ...newRoundData,
      questions: newRoundData.questions.filter((_, i) => i !== index),
    });
  };

  const handleQuestionChange = (index: number, value: string) => {
    const updated = [...newRoundData.questions];
    updated[index] = value;
    setNewRoundData({
      ...newRoundData,
      questions: updated,
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    const filteredQuestions = newRoundData.questions.filter(
      (q) => q.trim() !== ""
    );

    if (filteredQuestions.length === 0) {
      toast({
        title: "No questions",
        description: "Please add at least one question",
        variant: "destructive",
      });
      return;
    }

    setLoading(true);
    try {
      const roundNumber = rounds.length + 1;

      const roundResponse = await fetch(
        "http://localhost:5000/api/set_rounds/1",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            rounds: [
              {
                round_number: roundNumber,
                round_type: newRoundData.round_type,
                scheduled_time: newRoundData.scheduled_time,
                meeting_link: newRoundData.meeting_link,
              },
            ],
          }),
        }
      );

      if (!roundResponse.ok) {
        throw new Error("Failed to create round");
      }

      // Store questions for this round
      const questionsResponse = await fetch(
        `http://localhost:5000/api/rounds/1/${roundNumber}/questions`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            questions: filteredQuestions,
          }),
        }
      );

      if (!questionsResponse.ok) {
        throw new Error("Failed to store questions");
      }

      toast({
        title: "Success!",
        description: `Round ${roundNumber} added with ${filteredQuestions.length} questions`,
      });

      setNewRoundData({
        round_type: "Technical Interview",
        scheduled_time: "",
        meeting_link: "",
        questions: [""],
      });
      fetchRounds();
      onRoundsUpdated();
    } catch (error) {
      toast({
        title: "Error",
        description:
          error instanceof Error ? error.message : "Failed to add round",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      {/* Current Rounds */}
      <Card className="rounded-2xl shadow-md">
        <CardHeader>
          <CardTitle className="text-lg">Interview Rounds</CardTitle>
          <CardDescription className="text-xs">
            Configured rounds
          </CardDescription>
        </CardHeader>
        <CardContent>
          {rounds.length === 0 ? (
            <p className="text-xs text-muted-foreground text-center py-4">
              No rounds configured
            </p>
          ) : (
            <ScrollArea className="h-48">
              <div className="space-y-2 pr-4">
                {rounds.map((round) => (
                  <div
                    key={round.id}
                    className="border border-border rounded-lg p-3 bg-muted/30"
                  >
                    <button
                      onClick={() =>
                        setExpandedRound(
                          expandedRound === round.id ? null : round.id
                        )
                      }
                      className="w-full text-left font-semibold text-sm text-foreground hover:text-primary transition-colors"
                    >
                      Round {round.round_number}{" "}
                      {round.round_type && `- ${round.round_type}`}
                    </button>
                    {expandedRound === round.id && (
                      <div className="mt-2 pt-2 border-t border-border space-y-2">
                        {round.scheduled_time && (
                          <p className="text-xs text-muted-foreground">
                            <span className="font-medium">Time:</span>{" "}
                            {round.scheduled_time}
                          </p>
                        )}
                        {round.meeting_link && (
                          <p className="text-xs text-muted-foreground">
                            <span className="font-medium">Link:</span>{" "}
                            <a
                              href={round.meeting_link}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-primary hover:underline"
                            >
                              Join Meeting
                            </a>
                          </p>
                        )}
                        {round.questions && round.questions.length > 0 ? (
                          <div>
                            <p className="text-xs font-medium text-foreground mb-1">
                              Questions:
                            </p>
                            <ul className="space-y-1">
                              {round.questions.map((q, idx) => (
                                <li
                                  key={idx}
                                  className="text-xs text-muted-foreground"
                                >
                                  <span className="text-primary font-medium">
                                    {idx + 1}.
                                  </span>{" "}
                                  {q}
                                </li>
                              ))}
                            </ul>
                          </div>
                        ) : (
                          <p className="text-xs text-muted-foreground">
                            No questions
                          </p>
                        )}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </ScrollArea>
          )}
        </CardContent>
      </Card>

      {/* Add New Round */}
      <Card className="rounded-2xl shadow-md">
        <CardHeader>
          <CardTitle className="text-lg">Add Round</CardTitle>
          <CardDescription className="text-xs">
            New interview round
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-3">
            <div className="space-y-2">
              <label className="text-xs font-medium text-foreground">
                Round Type
              </label>
              <Input
                placeholder="e.g., Technical Interview, HR Round"
                value={newRoundData.round_type}
                onChange={(e) =>
                  setNewRoundData({
                    ...newRoundData,
                    round_type: e.target.value,
                  })
                }
                className="rounded-lg text-xs h-8"
              />
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-foreground">
                Scheduled Time
              </label>
              <Input
                placeholder="e.g., 2024-01-15 10:00 AM"
                value={newRoundData.scheduled_time}
                onChange={(e) =>
                  setNewRoundData({
                    ...newRoundData,
                    scheduled_time: e.target.value,
                  })
                }
                className="rounded-lg text-xs h-8"
              />
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-foreground">
                Meeting Link
              </label>
              <Input
                placeholder="e.g., https://zoom.us/..."
                value={newRoundData.meeting_link}
                onChange={(e) =>
                  setNewRoundData({
                    ...newRoundData,
                    meeting_link: e.target.value,
                  })
                }
                className="rounded-lg text-xs h-8"
              />
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-foreground">
                Questions
              </label>
              <div className="space-y-2 max-h-32 overflow-y-auto">
                {newRoundData.questions.map((question, index) => (
                  <div key={index} className="flex gap-2">
                    <Input
                      placeholder={`Q${index + 1}`}
                      value={question}
                      onChange={(e) =>
                        handleQuestionChange(index, e.target.value)
                      }
                      className="rounded-lg text-xs h-8"
                    />
                    {newRoundData.questions.length > 1 && (
                      <Button
                        type="button"
                        onClick={() => handleRemoveQuestion(index)}
                        variant="destructive"
                        className="rounded-lg h-8 px-2 text-xs"
                      >
                        ×
                      </Button>
                    )}
                  </div>
                ))}
              </div>
            </div>

            <Button
              type="button"
              onClick={handleAddQuestion}
              variant="outline"
              className="w-full rounded-lg h-8 text-xs bg-transparent"
            >
              + Add Question
            </Button>

            <Button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg h-8 text-xs font-medium"
            >
              {loading ? "Saving..." : "Save Round"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
