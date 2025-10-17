"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { useToast } from "@/hooks/use-toast"

interface JobDescriptionUploadProps {
  onUploadSuccess: () => void
}

export function JobDescriptionUpload({ onUploadSuccess }: JobDescriptionUploadProps) {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const { toast } = useToast()

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      if (selectedFile.type !== "application/pdf") {
        toast({
          title: "Invalid file type",
          description: "Please upload a PDF file",
          variant: "destructive",
        })
        return
      }
      setFile(selectedFile)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!file) {
      toast({
        title: "No file selected",
        description: "Please select a PDF file to upload",
        variant: "destructive",
      })
      return
    }

    setLoading(true)
    try {
      const formData = new FormData()
      formData.append("file", file)
      formData.append("job_id", "1") // Assuming job_id is 1 for the single job

      const response = await fetch("http://localhost:5000/api/upload_jd_file", {
        method: "POST",
        body: formData,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.error || "Upload failed")
      }

      toast({
        title: "Success!",
        description: "Job description uploaded successfully. It will replace the previous one.",
      })

      setFile(null)
      onUploadSuccess()
    } catch (error) {
      toast({
        title: "Error",
        description: error instanceof Error ? error.message : "Failed to upload job description",
        variant: "destructive",
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <Card className="rounded-2xl shadow-md">
      <CardHeader>
        <CardTitle>Upload Job Description</CardTitle>
        <CardDescription>
          Upload a PDF file with the job description. This will replace any previous job description.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="jd-file">Job Description (PDF)</Label>
            <div className="border-2 border-dashed border-border rounded-lg p-8 text-center hover:border-primary transition-colors cursor-pointer">
              <input id="jd-file" type="file" accept=".pdf" onChange={handleFileChange} className="hidden" />
              <label htmlFor="jd-file" className="cursor-pointer block">
                {file ? (
                  <div>
                    <p className="text-sm font-medium text-foreground">{file.name}</p>
                    <p className="text-xs text-muted-foreground mt-1">Click to change file</p>
                  </div>
                ) : (
                  <div>
                    <p className="text-sm font-medium text-foreground">Click to upload or drag and drop</p>
                    <p className="text-xs text-muted-foreground mt-1">PDF files only</p>
                  </div>
                )}
              </label>
            </div>
          </div>

          <Button type="submit" disabled={loading} className="w-full rounded-lg h-11 font-medium">
            {loading ? "Uploading..." : "Upload Job Description"}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
