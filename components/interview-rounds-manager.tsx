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

interface Round {
  round_number: number;
  questions: string[];
}

export function InterviewRoundsManager() {
  const [rounds, setRounds] = useState<Round[]>([]);
  const [newRoundQuestions, setNewRoundQuestions] = useState<string[]>([""]);
  const [loading, setLoading] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    fetchRounds();
  }, []);

  const fetchRounds = async () => {
    try {
      const response = await fetch("http://localhost:5000/api/rounds/1"); // job_id = 1
      if (response.ok) {
        const data = await response.json();
        setRounds(data.rounds || []);
      }
    } catch (error) {
      console.error("Failed to fetch rounds:", error);
    }
  };

  const handleAddQuestion = () => {
    setNewRoundQuestions([...newRoundQuestions, ""]);
  };

  const handleRemoveQuestion = (index: number) => {
    setNewRoundQuestions(newRoundQuestions.filter((_, i) => i !== index));
  };

  const handleQuestionChange = (index: number, value: string) => {
    const updated = [...newRoundQuestions];
    updated[index] = value;
    setNewRoundQuestions(updated);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    const filteredQuestions = newRoundQuestions.filter((q) => q.trim() !== "");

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
      const response = await fetch("http://localhost:5000/api/set_rounds/1", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rounds: [
            {
              round_number: rounds.length + 1,
              questions: filteredQuestions,
            },
          ],
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Failed to set rounds");
      }

      toast({
        title: "Success!",
        description: "Interview round added successfully",
      });

      setNewRoundQuestions([""]);
      fetchRounds();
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
    <div className="space-y-6">
      {/* Current Rounds */}
      <Card className="rounded-2xl shadow-md">
        <CardHeader>
          <CardTitle>Current Interview Rounds</CardTitle>
          <CardDescription>
            View all configured interview rounds for this job
          </CardDescription>
        </CardHeader>
        <CardContent>
          {rounds.length === 0 ? (
            <p className="text-center text-muted-foreground py-8">
              No interview rounds configured yet
            </p>
          ) : (
            <div className="space-y-4">
              {rounds.map((round) => (
                <div
                  key={round.round_number}
                  className="border border-border rounded-lg p-4"
                >
                  <h3 className="font-semibold text-foreground mb-3">
                    Round {round.round_number}
                  </h3>
                  <ul className="space-y-2">
                    {round.questions.map((question, idx) => (
                      <li
                        key={idx}
                        className="text-sm text-muted-foreground flex items-start gap-2"
                      >
                        <span className="text-primary font-medium">
                          {idx + 1}.
                        </span>
                        <span>{question}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Add New Round */}
      <Card className="rounded-2xl shadow-md">
        <CardHeader>
          <CardTitle>Add New Interview Round</CardTitle>
          <CardDescription>
            Add questions for the next interview round
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-3">
              {newRoundQuestions.map((question, index) => (
                <div key={index} className="flex gap-2">
                  <div className="flex-1">
                    <Input
                      placeholder={`Question ${index + 1}`}
                      value={question}
                      onChange={(e) =>
                        handleQuestionChange(index, e.target.value)
                      }
                      className="rounded-lg"
                    />
                  </div>
                  {newRoundQuestions.length > 1 && (
                    <Button
                      type="button"
                      onClick={() => handleRemoveQuestion(index)}
                      variant="destructive"
                      className="rounded-lg"
                    >
                      Remove
                    </Button>
                  )}
                </div>
              ))}
            </div>

            <Button
              type="button"
              onClick={handleAddQuestion}
              variant="outline"
              className="w-full rounded-lg bg-transparent"
            >
              + Add Question
            </Button>

            <Button
              type="submit"
              disabled={loading}
              className="w-full rounded-lg h-11 font-medium"
            >
              {loading ? "Saving..." : "Save Interview Round"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
