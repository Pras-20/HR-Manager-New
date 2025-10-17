"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { useToast } from "@/hooks/use-toast"

interface JobPostingFormProps {
  onJobCreated?: () => void
}

export function JobPostingForm({ onJobCreated }: JobPostingFormProps) {
  const [formData, setFormData] = useState({
    title: "",
    description: "",
    jd_text: "",
    skills: "",
  })
  const [loading, setLoading] = useState(false)
  const { toast } = useToast()

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target
    setFormData((prev) => ({ ...prev, [name]: value }))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!formData.title || !formData.description) {
      toast({
        title: "Missing fields",
        description: "Please fill in title and description",
        variant: "destructive",
      })
      return
    }

    setLoading(true)
    try {
      const skillsArray = formData.skills
        .split(",")
        .map((s) => s.trim())
        .filter((s) => s.length > 0)

      const response = await fetch("http://localhost:5000/api/post_job", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          title: formData.title,
          description: formData.description,
          jd_text: formData.jd_text || null,
          skills: skillsArray,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || "Failed to create job posting")
      }

      toast({
        title: "Success!",
        description: "Job posting created successfully",
      })

      // Reset form
      setFormData({
        title: "",
        description: "",
        jd_text: "",
        skills: "",
      })

      onJobCreated?.()
    } catch (error) {
      toast({
        title: "Error",
        description: error instanceof Error ? error.message : "Failed to create job posting",
        variant: "destructive",
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card className="rounded-2xl shadow-md">
      <CardHeader>
        <CardTitle>Post a New Job</CardTitle>
        <CardDescription>Create a new job posting for candidates to apply</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="title">Job Title</Label>
            <Input
              id="title"
              name="title"
              placeholder="e.g., Senior Software Engineer"
              value={formData.title}
              onChange={handleInputChange}
              className="rounded-lg"
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="description">Job Description</Label>
            <Textarea
              id="description"
              name="description"
              placeholder="Describe the job responsibilities, requirements, and benefits..."
              value={formData.description}
              onChange={handleInputChange}
              className="rounded-lg min-h-32"
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="jd_text">Job Description Details (Optional)</Label>
            <Textarea
              id="jd_text"
              name="jd_text"
              placeholder="Additional job description details..."
              value={formData.jd_text}
              onChange={handleInputChange}
              className="rounded-lg min-h-24"
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="skills">Required Skills (comma-separated)</Label>
            <Input
              id="skills"
              name="skills"
              placeholder="e.g., React, TypeScript, Node.js, PostgreSQL"
              value={formData.skills}
              onChange={handleInputChange}
              className="rounded-lg"
            />
          </div>

          <Button type="submit" disabled={loading} className="w-full rounded-lg h-11 font-medium">
            {loading ? "Creating..." : "Create Job Posting"}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
