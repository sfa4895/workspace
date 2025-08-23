import { useState, useEffect } from "react"
import { MapPin, Filter, SortAsc, Grid, List } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card"
import { Button } from "../components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select"
import { Checkbox } from "../components/ui/checkbox"
import { Slider } from "../components/ui/slider"
import { Sheet, SheetContent, SheetTrigger } from "../components/ui/sheet"
import { InstitutionCard } from "../components/InstitutionCard"
import { getInstitutions, Institution } from "../api/institutions"
import { useToast } from "../hooks/useToast"

const regions = [
  "Tashkent", "Samarkand", "Bukhara", "Andijan", "Fergana", "Namangan",
  "Kashkadarya", "Surkhandarya", "Khorezm", "Navoi", "Jizzakh", "Syrdarya", "Karakalpakstan"
]

const facilities = [
  "Library", "Laboratory", "Dormitory", "Sports Complex", "Computer Lab",
  "Workshop", "Conference Hall", "Internship Center"
]

export function InstitutionsPage() {
  const [institutions, setInstitutions] = useState<Institution[]>([])
  const [filteredInstitutions, setFilteredInstitutions] = useState<Institution[]>([])
  const [loading, setLoading] = useState(true)
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid')
  const [sortBy, setSortBy] = useState('name')
  const [filters, setFilters] = useState({
    region: '',
    ownership: '',
    facilities: [] as string[],
    capacityRange: [0, 20000]
  })
  const { toast } = useToast()

  useEffect(() => {
    const fetchInstitutions = async () => {
      try {
        console.log('Fetching institutions with filters:', filters)
        const response = await getInstitutions(filters) as { institutions: Institution[] }
        setInstitutions(response.institutions)
        setFilteredInstitutions(response.institutions)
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
  }, [filters, toast])

  const applyFilters = () => {
    let filtered = [...institutions]

    if (filters.region) {
      filtered = filtered.filter(inst => inst.location.region === filters.region)
    }

    if (filters.ownership) {
      filtered = filtered.filter(inst => inst.ownership === filters.ownership)
    }

    if (filters.facilities.length > 0) {
      filtered = filtered.filter(inst =>
        filters.facilities.some(facility => inst.facilities.includes(facility))
      )
    }

    filtered = filtered.filter(inst =>
      inst.capacity >= filters.capacityRange[0] && inst.capacity <= filters.capacityRange[1]
    )

    // Apply sorting
    switch (sortBy) {
      case 'name':
        filtered.sort((a, b) => a.name.localeCompare(b.name))
        break
      case 'capacity':
        filtered.sort((a, b) => b.capacity - a.capacity)
        break
      case 'employment':
        filtered.sort((a, b) => b.statistics.employmentRate - a.statistics.employmentRate)
        break
    }

    setFilteredInstitutions(filtered)
  }

  useEffect(() => {
    applyFilters()
  }, [institutions, sortBy])

  const handleFacilityChange = (facility: string, checked: boolean) => {
    setFilters(prev => ({
      ...prev,
      facilities: checked
        ? [...prev.facilities, facility]
        : prev.facilities.filter(f => f !== facility)
    }))
  }

  const FilterPanel = () => (
    <div className="space-y-6">
      <div>
        <h3 className="font-semibold mb-3">Region</h3>
        <Select value={filters.region} onValueChange={(value) => setFilters(prev => ({ ...prev, region: value }))}>
          <SelectTrigger>
            <SelectValue placeholder="All regions" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="">All regions</SelectItem>
            {regions.map(region => (
              <SelectItem key={region} value={region}>{region}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div>
        <h3 className="font-semibold mb-3">Ownership</h3>
        <Select value={filters.ownership} onValueChange={(value) => setFilters(prev => ({ ...prev, ownership: value }))}>
          <SelectTrigger>
            <SelectValue placeholder="All types" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="">All types</SelectItem>
            <SelectItem value="state">State</SelectItem>
            <SelectItem value="private">Private</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div>
        <h3 className="font-semibold mb-3">Capacity Range</h3>
        <div className="px-2">
          <Slider
            value={filters.capacityRange}
            onValueChange={(value) => setFilters(prev => ({ ...prev, capacityRange: value }))}
            max={20000}
            min={0}
            step={1000}
            className="w-full"
          />
          <div className="flex justify-between text-sm text-muted-foreground mt-2">
            <span>{filters.capacityRange[0].toLocaleString()}</span>
            <span>{filters.capacityRange[1].toLocaleString()}</span>
          </div>
        </div>
      </div>

      <div>
        <h3 className="font-semibold mb-3">Facilities</h3>
        <div className="space-y-2">
          {facilities.map(facility => (
            <div key={facility} className="flex items-center space-x-2">
              <Checkbox
                id={facility}
                checked={filters.facilities.includes(facility)}
                onCheckedChange={(checked) => handleFacilityChange(facility, checked as boolean)}
              />
              <label htmlFor={facility} className="text-sm">{facility}</label>
            </div>
          ))}
        </div>
      </div>

      <Button onClick={applyFilters} className="w-full">
        Apply Filters
      </Button>
    </div>
  )

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-4">Educational Institutions</h1>
        <p className="text-muted-foreground">
          Explore {institutions.length} educational institutions across Uzbekistan
        </p>
      </div>

      <div className="flex flex-col lg:flex-row gap-8">
        {/* Desktop Filters */}
        <div className="hidden lg:block w-80">
          <Card className="sticky top-24 bg-white/80 backdrop-blur-sm">
            <CardHeader>
              <CardTitle className="flex items-center">
                <Filter className="mr-2 h-5 w-5" />
                Filters
              </CardTitle>
            </CardHeader>
            <CardContent>
              <FilterPanel />
            </CardContent>
          </Card>
        </div>

        {/* Main Content */}
        <div className="flex-1">
          {/* Controls */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center space-x-4">
              {/* Mobile Filter Button */}
              <Sheet>
                <SheetTrigger asChild className="lg:hidden">
                  <Button variant="outline">
                    <Filter className="mr-2 h-4 w-4" />
                    Filters
                  </Button>
                </SheetTrigger>
                <SheetContent side="left" className="w-80">
                  <div className="mt-8">
                    <FilterPanel />
                  </div>
                </SheetContent>
              </Sheet>

              <Select value={sortBy} onValueChange={setSortBy}>
                <SelectTrigger className="w-48">
                  <SortAsc className="mr-2 h-4 w-4" />
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="name">Sort by Name</SelectItem>
                  <SelectItem value="capacity">Sort by Capacity</SelectItem>
                  <SelectItem value="employment">Sort by Employment Rate</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="flex items-center space-x-2">
              <Button
                variant={viewMode === 'grid' ? 'default' : 'outline'}
                size="sm"
                onClick={() => setViewMode('grid')}
              >
                <Grid className="h-4 w-4" />
              </Button>
              <Button
                variant={viewMode === 'list' ? 'default' : 'outline'}
                size="sm"
                onClick={() => setViewMode('list')}
              >
                <List className="h-4 w-4" />
              </Button>
            </div>
          </div>

          {/* Results */}
          {loading ? (
            <div className={`grid gap-6 ${viewMode === 'grid' ? 'grid-cols-1 md:grid-cols-2 xl:grid-cols-3' : 'grid-cols-1'}`}>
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
          ) : filteredInstitutions.length > 0 ? (
            <div className={`grid gap-6 ${viewMode === 'grid' ? 'grid-cols-1 md:grid-cols-2 xl:grid-cols-3' : 'grid-cols-1'}`}>
              {filteredInstitutions.map((institution) => (
                <InstitutionCard key={institution._id} institution={institution} />
              ))}
            </div>
          ) : (
            <Card className="text-center py-12">
              <CardContent>
                <MapPin className="h-12 w-12 mx-auto mb-4 text-muted-foreground" />
                <h3 className="text-lg font-semibold mb-2">No institutions found</h3>
                <p className="text-muted-foreground">
                  Try adjusting your filters to see more results
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}