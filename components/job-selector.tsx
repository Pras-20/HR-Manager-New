"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Badge } from "@/components/ui/badge"
import { useToast } from "@/hooks/use-toast"

interface Job {
  id: number
  title: string
  description: string
  jd_text: string | null
  skills: string | null
}

interface JobSelectorProps {
  selectedJobId: string
  onJobSelect: (jobId: string, job: Job) => void
}

export function JobSelector({ selectedJobId, onJobSelect }: JobSelectorProps) {
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedJob, setSelectedJob] = useState<Job | null>(null)
  const { toast } = useToast()

  useEffect(() => {
    fetchJobs()
  }, [])

  const fetchJobs = async () => {
    try {
      setLoading(true)
      const response = await fetch("http://localhost:5000/api/jobs")
      if (!response.ok) throw new Error("Failed to fetch jobs")
      const data = await response.json()
      setJobs(data.jobs || [])
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to load job listings",
        variant: "destructive",
      })
    } finally {
      setLoading(false)
    }
  }

  const handleJobChange = (jobId: string) => {
    const job = jobs.find((j) => j.id.toString() === jobId)
    if (job) {
      setSelectedJob(job)
      onJobSelect(jobId, job)
    }
  }

  if (loading) {
    return <p className="text-muted-foreground">Loading jobs...</p>
  }

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <label className="text-sm font-medium text-foreground">Select a Job Position</label>
        <Select value={selectedJobId} onValueChange={handleJobChange}>
          <SelectTrigger className="rounded-lg">
            <SelectValue placeholder="Select a position" />
          </SelectTrigger>
          <SelectContent>
            {jobs.map((job) => (
              <SelectItem key={job.id} value={job.id.toString()}>
                {job.title}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {selectedJob && (
        <Card className="rounded-2xl shadow-md bg-muted/50">
          <CardHeader>
            <CardTitle className="text-lg">{selectedJob.title}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <h4 className="font-semibold text-foreground mb-2 text-sm">Job Description</h4>
              <p className="text-sm text-muted-foreground whitespace-pre-wrap">{selectedJob.description}</p>
            </div>

            {selectedJob.jd_text && (
              <div>
                <h4 className="font-semibold text-foreground mb-2 text-sm">Additional Details</h4>
                <p className="text-sm text-muted-foreground whitespace-pre-wrap">{selectedJob.jd_text}</p>
              </div>
            )}

            {selectedJob.skills && (
              <div>
                <h4 className="font-semibold text-foreground mb-2 text-sm">Required Skills</h4>
                <div className="flex flex-wrap gap-2">
                  {selectedJob.skills.split(",").map((skill, idx) => (
                    <Badge key={idx} variant="secondary" className="rounded-full text-xs">
                      {skill.trim()}
                    </Badge>
                  ))}
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
