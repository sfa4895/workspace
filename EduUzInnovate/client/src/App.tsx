import { BrowserRouter as Router, Routes, Route } from "react-router-dom"
import { ThemeProvider } from "./components/ui/theme-provider"
import { Toaster } from "./components/ui/toaster"
import { Layout } from "./components/Layout"
import { HomePage } from "./pages/HomePage"
import { SearchPage } from "./pages/SearchPage"
import { InstitutionsPage } from "./pages/InstitutionsPage"
import { InstitutionProfilePage } from "./pages/InstitutionProfilePage"
import { JobRequirementsPage } from "./pages/JobRequirementsPage"
import { MapPage } from "./pages/MapPage"
import { VacanciesPage } from "./pages/VacanciesPage"
import { ProgramsPage } from "./pages/ProgramsPage"
import { ClassifiersPage } from "./pages/ClassifiersPage"
import { CertificatesPage } from "./pages/CertificatesPage"
import { CouncilsPage } from "./pages/CouncilsPage"
import { CentersPage } from "./pages/CentersPage"
import { SchoolsPage } from "./pages/SchoolsPage"
import { BlankPage } from "./pages/BlankPage"

function App() {
  return (
    <ThemeProvider defaultTheme="light" storageKey="ui-theme">
      <Router>
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<HomePage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/institutions" element={<InstitutionsPage />} />
            <Route path="/institutions/:id" element={<InstitutionProfilePage />} />
            <Route path="/job-requirements" element={<JobRequirementsPage />} />
            <Route path="/map" element={<MapPage />} />
            <Route path="/vacancies" element={<VacanciesPage />} />
            <Route path="/programs" element={<ProgramsPage />} />
            <Route path="/classifiers" element={<ClassifiersPage />} />
            <Route path="/certificates" element={<CertificatesPage />} />
            <Route path="/councils" element={<CouncilsPage />} />
            <Route path="/centers" element={<CentersPage />} />
            <Route path="/schools" element={<SchoolsPage />} />
          </Route>
          <Route path="*" element={<BlankPage />} />
        </Routes>
      </Router>
      <Toaster />
    </ThemeProvider>
  )
}

export default App