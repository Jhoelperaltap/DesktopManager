import { ProjectHeader } from "@/components/project-header"
import { DeliverablesGrid } from "@/components/deliverables-grid"
import { TechStackSection } from "@/components/tech-stack-section"
import { SecuritySection } from "@/components/security-section"
import { ArchitectureSection } from "@/components/architecture-section"
import { Phase2Overview } from "@/components/phase2-overview"
import { Phase2TasksGrid } from "@/components/phase2-tasks-grid"
import { SignallingArchitecture } from "@/components/signalling-architecture"
import { IntegrationFlow } from "@/components/integration-flow"
import { DeploymentSection } from "@/components/deployment-section"

export default function Home() {
  return (
    <div className="min-h-screen bg-background">
      <ProjectHeader />
      <main className="container mx-auto px-4 py-8 space-y-8">
        {/* Updated to show Phase 2 components */}
        <Phase2Overview />
        <Phase2TasksGrid />
        {/* </CHANGE> */}
        <ArchitectureSection />
        {/* Updated to show Phase 2 components */}
        <SignallingArchitecture />
        {/* </CHANGE> */}
        <DeliverablesGrid />
        <TechStackSection />
        <SecuritySection />
        {/* Updated to show Phase 2 components */}
        <IntegrationFlow />
        <DeploymentSection />
        {/* </CHANGE> */}
      </main>
    </div>
  )
}
