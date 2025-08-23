import { Link } from "react-router-dom"
import { GraduationCap } from "lucide-react"

export function Footer() {
  return (
    <footer className="border-t bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="container px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          <div className="space-y-4">
            <div className="flex items-center space-x-2">
              <GraduationCap className="h-6 w-6 text-primary" />
              <span className="font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                EduPortal UZ
              </span>
            </div>
            <p className="text-sm text-muted-foreground">
              Professional Education Portal for Uzbekistan's vocational education system
            </p>
          </div>
          
          <div className="space-y-4">
            <h4 className="font-semibold">Quick Links</h4>
            <div className="space-y-2 text-sm">
              <Link to="/institutions" className="block text-muted-foreground hover:text-foreground transition-colors">
                Educational Institutions
              </Link>
              <Link to="/job-requirements" className="block text-muted-foreground hover:text-foreground transition-colors">
                Job Requirements
              </Link>
              <Link to="/map" className="block text-muted-foreground hover:text-foreground transition-colors">
                Interactive Map
              </Link>
            </div>
          </div>
          
          <div className="space-y-4">
            <h4 className="font-semibold">Resources</h4>
            <div className="space-y-2 text-sm">
              <Link to="/programs" className="block text-muted-foreground hover:text-foreground transition-colors">
                Programs
              </Link>
              <Link to="/certificates" className="block text-muted-foreground hover:text-foreground transition-colors">
                Certificates
              </Link>
              <Link to="/classifiers" className="block text-muted-foreground hover:text-foreground transition-colors">
                Classifiers
              </Link>
            </div>
          </div>
          
          <div className="space-y-4">
            <h4 className="font-semibold">Support</h4>
            <div className="space-y-2 text-sm">
              <Link to="/about" className="block text-muted-foreground hover:text-foreground transition-colors">
                About Us
              </Link>
              <Link to="/contact" className="block text-muted-foreground hover:text-foreground transition-colors">
                Contact
              </Link>
              <Link to="/public-offer" className="block text-muted-foreground hover:text-foreground transition-colors">
                Public Offer
              </Link>
            </div>
          </div>
        </div>
        
        <div className="border-t mt-8 pt-8 text-center text-sm text-muted-foreground">
          <p>&copy; 2024 EduPortal UZ. All rights reserved.</p>
        </div>
      </div>
    </footer>
  )
}