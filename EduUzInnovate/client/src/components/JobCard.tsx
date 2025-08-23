import { Briefcase, Clock, Award, MapPin } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card"
import { Badge } from "./ui/badge"
import { JobRequirement } from "../api/jobs"

interface JobCardProps {
  job: JobRequirement
}

export function JobCard({ job }: JobCardProps) {
  return (
    <Card className="hover:shadow-lg transition-all duration-300 bg-white/80 backdrop-blur-sm border-0 shadow-md hover:shadow-xl hover:-translate-y-1">
      <CardHeader className="pb-3">
        <CardTitle className="text-lg font-semibold text-gray-900 flex items-center">
          <Briefcase className="h-5 w-5 mr-2 text-blue-500" />
          {job.title}
        </CardTitle>
        <Badge variant="secondary" className="w-fit">
          NQF Level {job.nqfLevel}
        </Badge>
      </CardHeader>

      <CardContent className="space-y-4">
        <p className="text-sm text-muted-foreground line-clamp-3">
          {job.description}
        </p>

        <div className="flex items-center text-sm text-muted-foreground">
          <Clock className="h-4 w-4 mr-2 text-green-500" />
          {job.experienceYears} years experience required
        </div>

        <div className="space-y-2">
          <h4 className="text-sm font-medium">Required Skills:</h4>
          <div className="flex flex-wrap gap-1">
            {job.requiredSkills.slice(0, 4).map((skill, index) => (
              <Badge key={index} variant="outline" className="text-xs">
                {skill}
              </Badge>
            ))}
            {job.requiredSkills.length > 4 && (
              <Badge variant="outline" className="text-xs">
                +{job.requiredSkills.length - 4} more
              </Badge>
            )}
          </div>
        </div>

        {job.certificates.length > 0 && (
          <div className="space-y-2">
            <h4 className="text-sm font-medium flex items-center">
              <Award className="h-4 w-4 mr-1 text-yellow-500" />
              Certificates:
            </h4>
            <div className="flex flex-wrap gap-1">
              {job.certificates.slice(0, 2).map((cert, index) => (
                <Badge key={index} variant="secondary" className="text-xs">
                  {cert}
                </Badge>
              ))}
              {job.certificates.length > 2 && (
                <Badge variant="secondary" className="text-xs">
                  +{job.certificates.length - 2} more
                </Badge>
              )}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}