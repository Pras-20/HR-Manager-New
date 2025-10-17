import { Navbar } from "@/components/navbar"
import { UploadForm } from "@/components/upload-form"
import { JobDescriptionDisplay } from "@/components/job-description-display"

export default function ApplyPage() {
  return (
    <>
      <Navbar />
      <main className="min-h-screen bg-background py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto">
          <div className="mb-8">
            <h1 className="text-4xl font-bold text-foreground mb-2">Apply for a Job</h1>
            <p className="text-muted-foreground">View the job description and submit your application</p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <UploadForm />
            </div>
            <div>
              <JobDescriptionDisplay />
            </div>
          </div>
        </div>
      </main>
    </>
  )
}
