import { useState, useEffect } from "react"
import { Link } from "react-router-dom"
import { MapPin, Briefcase, GraduationCap, Search, TrendingUp, Users, Award } from "lucide-react"
import { Button } from "../components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card"
import { Carousel, CarouselContent, CarouselItem, CarouselNext, CarouselPrevious } from "../components/ui/carousel"
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "../components/ui/accordion"
import { SearchBar } from "../components/SearchBar"
import { InstitutionCard } from "../components/InstitutionCard"
import { getInstitutions, Institution } from "../api/institutions"
import { useNavigate } from "react-router-dom"
import { useToast } from "../hooks/useToast"

const popularJobs = [
  "Software Developer", "Mechanical Engineer", "Tourism Manager", "Accountant",
  "Marketing Specialist", "Civil Engineer", "Graphic Designer", "Teacher"
]

const faqItems = [
  {
    question: "How do I find educational institutions in my region?",
    answer: "Use our interactive map or browse the institutions page with regional filters to find educational opportunities near you."
  },
  {
    question: "What are the admission requirements for vocational programs?",
    answer: "Admission requirements vary by program and institution. Check individual institution profiles for specific requirements including academic qualifications and entrance exams."
  },
  {
    question: "How can I verify the accreditation of an institution?",
    answer: "All institutions listed on our portal are officially recognized. You can check their accreditation status in their detailed profiles."
  },
  {
    question: "Are there scholarship opportunities available?",
    answer: "Yes, many institutions offer grants and scholarships. Check the 'Student Support' section in institution profiles for available financial aid options."
  }
]

export function HomePage() {
  const [institutions, setInstitutions] = useState<Institution[]>([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()
  const { toast } = useToast()

  useEffect(() => {
    const fetchInstitutions = async () => {
      try {
        console.log('Fetching recommended institutions for homepage')
        const response = await getInstitutions() as { institutions: Institution[] }
        setInstitutions(response.institutions.slice(0, 6)) // Show only first 6
      } catch (error) {
        console.error('Error fetching institutions:', error)
        toast({
          title: "Error",
          description: "Failed to load institutions. Please try again.",
          variant: "destructive"
        })
      } finally {
        setLoading(false)
      }
    }

    fetchInstitutions()
  }, [toast])

  const handleSearch = (query: string, filters: string[]) => {
    console.log('Homepage search:', query, filters)
    navigate(`/search?q=${encodeURIComponent(query)}&types=${filters.join(',')}`)
  }

  return (
    <div className="space-y-16 pb-16">
      {/* Hero Section */}
      <section className="relative py-20 px-4">
        <div className="container mx-auto text-center">
          <h1 className="text-4xl md:text-6xl font-bold mb-6 bg-gradient-to-r from-blue-600 via-purple-600 to-teal-600 bg-clip-text text-transparent">
            Professional Education Portal
          </h1>
          <p className="text-xl md:text-2xl text-muted-foreground mb-12 max-w-3xl mx-auto">
            Discover vocational education opportunities across Uzbekistan. Explore institutions, programs, and career pathways.
          </p>
          
          <div className="flex flex-col md:flex-row gap-4 justify-center mb-16">
            <Link to="/institutions">
              <Button size="lg" className="bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white px-8 py-4 text-lg">
                <GraduationCap className="mr-2 h-5 w-5" />
                Institutions
              </Button>
            </Link>
            <Link to="/map">
              <Button size="lg" variant="outline" className="border-2 border-purple-600 text-purple-600 hover:bg-purple-600 hover:text-white px-8 py-4 text-lg">
                <MapPin className="mr-2 h-5 w-5" />
                Interactive Map
              </Button>
            </Link>
            <Link to="/job-requirements">
              <Button size="lg" variant="outline" className="border-2 border-teal-600 text-teal-600 hover:bg-teal-600 hover:text-white px-8 py-4 text-lg">
                <Briefcase className="mr-2 h-5 w-5" />
                Job Requirements
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Search Section */}
      <section className="px-4">
        <div className="container mx-auto">
          <Card className="bg-white/60 backdrop-blur-lg border-0 shadow-xl">
            <CardHeader className="text-center pb-8">
              <CardTitle className="text-2xl font-bold flex items-center justify-center">
                <Search className="mr-2 h-6 w-6 text-blue-600" />
                Find Your Path
              </CardTitle>
              <p className="text-muted-foreground">
                Search across institutions, programs, job requirements, and more
              </p>
            </CardHeader>
            <CardContent>
              <SearchBar 
                onSearch={handleSearch}
                placeholder="Search for institutions, programs, jobs..."
              />
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Stats Section */}
      <section className="px-4">
        <div className="container mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <Card className="text-center bg-gradient-to-br from-blue-50 to-blue-100 border-0 shadow-lg">
              <CardContent className="pt-6">
                <GraduationCap className="h-12 w-12 mx-auto mb-4 text-blue-600" />
                <h3 className="text-3xl font-bold text-blue-900 mb-2">150+</h3>
                <p className="text-blue-700">Educational Institutions</p>
              </CardContent>
            </Card>
            <Card className="text-center bg-gradient-to-br from-purple-50 to-purple-100 border-0 shadow-lg">
              <CardContent className="pt-6">
                <Users className="h-12 w-12 mx-auto mb-4 text-purple-600" />
                <h3 className="text-3xl font-bold text-purple-900 mb-2">50,000+</h3>
                <p className="text-purple-700">Students Enrolled</p>
              </CardContent>
            </Card>
            <Card className="text-center bg-gradient-to-br from-teal-50 to-teal-100 border-0 shadow-lg">
              <CardContent className="pt-6">
                <Award className="h-12 w-12 mx-auto mb-4 text-teal-600" />
                <h3 className="text-3xl font-bold text-teal-900 mb-2">200+</h3>
                <p className="text-teal-700">Career Programs</p>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* Recommended Institutions */}
      <section className="px-4">
        <div className="container mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-4">Recommended Institutions</h2>
            <p className="text-muted-foreground text-lg">
              Explore top-rated educational institutions across Uzbekistan
            </p>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[...Array(6)].map((_, i) => (
                <Card key={i} className="animate-pulse">
                  <CardHeader>
                    <div className="h-48 bg-gray-200 rounded-lg mb-4"></div>
                    <div className="h-6 bg-gray-200 rounded mb-2"></div>
                    <div className="h-4 bg-gray-200 rounded w-1/2"></div>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2">
                      <div className="h-4 bg-gray-200 rounded"></div>
                      <div className="h-4 bg-gray-200 rounded"></div>
                      <div className="h-4 bg-gray-200 rounded w-3/4"></div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {institutions.map((institution) => (
                <InstitutionCard key={institution._id} institution={institution} />
              ))}
            </div>
          )}

          <div className="text-center mt-8">
            <Link to="/institutions">
              <Button size="lg" variant="outline" className="border-2">
                View All Institutions
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Popular Jobs */}
      <section className="px-4">
        <div className="container mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-4 flex items-center justify-center">
              <TrendingUp className="mr-2 h-8 w-8 text-orange-600" />
              Popular Career Paths
            </h2>
            <p className="text-muted-foreground text-lg">
              Explore trending occupations and career opportunities
            </p>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {popularJobs.map((job, index) => (
              <Link key={index} to={`/job-requirements?search=${encodeURIComponent(job)}`}>
                <Card className="hover:shadow-lg transition-all duration-300 bg-white/80 backdrop-blur-sm border-0 shadow-md hover:shadow-xl hover:-translate-y-1 cursor-pointer">
                  <CardContent className="p-4 text-center">
                    <p className="font-medium text-sm">{job}</p>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="px-4">
        <div className="container mx-auto max-w-4xl">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold mb-4">Frequently Asked Questions</h2>
            <p className="text-muted-foreground text-lg">
              Get answers to common questions about vocational education
            </p>
          </div>

          <Card className="bg-white/80 backdrop-blur-sm border-0 shadow-lg">
            <CardContent className="p-6">
              <Accordion type="single" collapsible className="w-full">
                {faqItems.map((item, index) => (
                  <AccordionItem key={index} value={`item-${index}`}>
                    <AccordionTrigger className="text-left">
                      {item.question}
                    </AccordionTrigger>
                    <AccordionContent className="text-muted-foreground">
                      {item.answer}
                    </AccordionContent>
                  </AccordionItem>
                ))}
              </Accordion>
            </CardContent>
          </Card>
        </div>
      </section>
    </div>
  )
}