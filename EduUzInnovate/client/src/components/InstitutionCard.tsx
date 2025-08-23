import { MapPin, Users, GraduationCap, ExternalLink } from "lucide-react"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "./ui/card"
import { Button } from "./ui/button"
import { Badge } from "./ui/badge"
import { Institution } from "../api/institutions"
import { Link } from "react-router-dom"

interface InstitutionCardProps {
  institution: Institution
}

export function InstitutionCard({ institution }: InstitutionCardProps) {
  return (
    <Card className="group hover:shadow-lg transition-all duration-300 bg-white/80 backdrop-blur-sm border-0 shadow-md hover:shadow-xl hover:-translate-y-1">
      <CardHeader className="pb-3">
        {institution.image && (
          <div className="w-full h-48 rounded-lg overflow-hidden mb-4">
            <img
              src={institution.image}
              alt={institution.name}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            />
          </div>
        )}
        <CardTitle className="text-lg font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">
          {institution.name}
        </CardTitle>
        <Badge variant="secondary" className="w-fit">
          {institution.type}
        </Badge>
      </CardHeader>

      <CardContent className="space-y-3">
        <div className="flex items-center text-sm text-muted-foreground">
          <MapPin className="h-4 w-4 mr-2 text-blue-500" />
          {institution.location.district}, {institution.location.region}
        </div>

        <div className="flex items-center text-sm text-muted-foreground">
          <Users className="h-4 w-4 mr-2 text-green-500" />
          Capacity: {institution.capacity.toLocaleString()} students
        </div>

        <div className="flex items-center text-sm text-muted-foreground">
          <GraduationCap className="h-4 w-4 mr-2 text-purple-500" />
          Employment Rate: {institution.statistics.employmentRate}%
        </div>

        <div className="flex flex-wrap gap-1 mt-3">
          {institution.programs.slice(0, 3).map((program, index) => (
            <Badge key={index} variant="outline" className="text-xs">
              {program}
            </Badge>
          ))}
          {institution.programs.length > 3 && (
            <Badge variant="outline" className="text-xs">
              +{institution.programs.length - 3} more
            </Badge>
          )}
        </div>
      </CardContent>

      <CardFooter>
        <Link to={`/institutions/${institution._id}`} className="w-full">
          <Button className="w-full bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700">
            View Profile
            <ExternalLink className="h-4 w-4 ml-2" />
          </Button>
        </Link>
      </CardFooter>
    </Card>
  )
}