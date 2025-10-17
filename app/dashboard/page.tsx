"use client"

import { useState } from "react"
import { Navbar } from "@/components/navbar"
import { CandidateTable } from "@/components/candidate-table"
import { JobDescriptionForm } from "@/components/job-description-form"
import { InterviewRoundsSidebar } from "@/components/interview-rounds-sidebar"

export default function DashboardPage() {
  const [refreshKey, setRefreshKey] = useState(0)

  const handleJobDescriptionUpdated = () => {
    setRefreshKey((prev) => prev + 1)
  }

  const handleRoundsUpdated = () => {
    setRefreshKey((prev) => prev + 1)
  }

  return (
    <>
      <Navbar />
      <main className="min-h-screen bg-background py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-foreground mb-2">HR Dashboard</h1>
            <p className="text-muted-foreground">Manage job description, interview rounds, and track all applicants</p>
          </div>

          <div className="space-y-6">
            {/* Job Description Form */}
            <JobDescriptionForm onSuccess={handleJobDescriptionUpdated} />

            {/* Candidates and Interview Rounds */}
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
              <div className="lg:col-span-3">
                <CandidateTable key={refreshKey} />
              </div>
              <div className="lg:col-span-1">
                <InterviewRoundsSidebar key={refreshKey} onRoundsUpdated={handleRoundsUpdated} />
              </div>
            </div>
          </div>
        </div>
      </main>
    </>
  )
}
