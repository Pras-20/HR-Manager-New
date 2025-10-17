"use client"

import { useEffect, useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { useToast } from "@/hooks/use-toast"

interface Job {
  id: number
  title: string
  description: string
  jd_text: string | null
  skills: string | null
  created_at: string
}

export function JobListings() {
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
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

  if (loading) {
    return (
      <Card className="rounded-2xl shadow-md">
        <CardContent className="pt-6">
          <p className="text-center text-muted-foreground">Loading jobs...</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="space-y-4">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-foreground mb-2">Active Job Postings</h2>
        <p className="text-muted-foreground">Total: {jobs.length} open position(s)</p>
      </div>

      {jobs.length === 0 ? (
        <Card className="rounded-2xl shadow-md">
          <CardContent className="pt-6">
            <p className="text-center text-muted-foreground py-8">No job postings yet. Create one to get started!</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4">
          {jobs.map((job) => (
            <Card key={job.id} className="rounded-2xl shadow-md hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div>
                    <CardTitle className="text-xl">{job.title}</CardTitle>
                    <CardDescription className="text-xs mt-1">
                      Posted: {new Date(job.created_at).toLocaleDateString()}
                    </CardDescription>
                  </div>
                  <Badge variant="outline" className="rounded-full">
                    ID: {job.id}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <h4 className="font-semibold text-foreground mb-2">Description</h4>
                  <p className="text-sm text-muted-foreground line-clamp-3">{job.description}</p>
                </div>

                {job.jd_text && (
                  <div>
                    <h4 className="font-semibold text-foreground mb-2">Details</h4>
                    <p className="text-sm text-muted-foreground line-clamp-2">{job.jd_text}</p>
                  </div>
                )}

                {job.skills && (
                  <div>
                    <h4 className="font-semibold text-foreground mb-2">Required Skills</h4>
                    <div className="flex flex-wrap gap-2">
                      {job.skills.split(",").map((skill, idx) => (
                        <Badge key={idx} variant="secondary" className="rounded-full">
                          {skill.trim()}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
