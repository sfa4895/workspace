import api from './api';

export interface JobRequirement {
  _id: string;
  title: string;
  description: string;
  nqfLevel: number;
  requiredSkills: string[];
  certificates: string[];
  experienceYears: number;
  healthRestrictions?: string[];
  professionalStandards: string;
  relatedInstitutions: string[];
}

// Description: Get all job requirements
// Endpoint: GET /api/jobs
// Request: { filters?: { nqfLevel?: number, skills?: string[] } }
// Response: { jobs: JobRequirement[] }
export const getJobRequirements = (filters?: any) => {
  console.log('Fetching job requirements with filters:', filters);
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        jobs: [
          {
            _id: '1',
            title: 'Software Developer',
            description: 'Develop and maintain software applications using modern programming languages and frameworks.',
            nqfLevel: 6,
            requiredSkills: ['Programming', 'Database Management', 'Problem Solving', 'Team Collaboration'],
            certificates: ['Microsoft Certified Developer', 'Oracle Java Certification'],
            experienceYears: 2,
            professionalStandards: 'IT Professional Standards v2.1',
            relatedInstitutions: ['1', '2']
          },
          {
            _id: '2',
            title: 'Mechanical Engineer',
            description: 'Design, develop, and test mechanical devices and systems.',
            nqfLevel: 7,
            requiredSkills: ['CAD Software', 'Materials Science', 'Project Management', 'Quality Control'],
            certificates: ['Professional Engineer License', 'AutoCAD Certification'],
            experienceYears: 3,
            healthRestrictions: ['No color blindness'],
            professionalStandards: 'Engineering Professional Standards v3.0',
            relatedInstitutions: ['1', '3']
          },
          {
            _id: '3',
            title: 'Tourism Manager',
            description: 'Plan and coordinate tourism activities and services.',
            nqfLevel: 5,
            requiredSkills: ['Customer Service', 'Event Planning', 'Marketing', 'Foreign Languages'],
            certificates: ['Tourism Management Certificate', 'IATA Certification'],
            experienceYears: 1,
            professionalStandards: 'Tourism Industry Standards v1.5',
            relatedInstitutions: ['2']
          }
        ]
      });
    }, 600);
  });
};