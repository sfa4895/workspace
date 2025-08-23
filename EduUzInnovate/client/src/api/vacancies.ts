import api from './api';

export interface Vacancy {
  _id: string;
  title: string;
  company: string;
  location: string;
  type: 'full-time' | 'part-time' | 'contract' | 'internship';
  requirements: string[];
  skills: string[];
  experience: string;
  salary?: {
    min: number;
    max: number;
    currency: string;
  };
  contact: {
    email: string;
    phone?: string;
  };
  postedDate: string;
  deadline: string;
}

// Description: Get all job vacancies
// Endpoint: GET /api/vacancies
// Request: { filters?: { type?: string, location?: string } }
// Response: { vacancies: Vacancy[] }
export const getVacancies = (filters?: any) => {
  console.log('Fetching vacancies with filters:', filters);
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        vacancies: [
          {
            _id: '1',
            title: 'Frontend Developer',
            company: 'TechCorp Uzbekistan',
            location: 'Tashkent',
            type: 'full-time',
            requirements: ['Bachelor\'s degree in Computer Science', '2+ years experience', 'React.js proficiency'],
            skills: ['JavaScript', 'React', 'TypeScript', 'CSS', 'HTML'],
            experience: '2-4 years',
            salary: {
              min: 8000000,
              max: 15000000,
              currency: 'UZS'
            },
            contact: {
              email: 'hr@techcorp.uz',
              phone: '+998 71 123 4567'
            },
            postedDate: '2024-01-15',
            deadline: '2024-02-15'
          },
          {
            _id: '2',
            title: 'Mechanical Engineer',
            company: 'Industrial Solutions LLC',
            location: 'Bukhara',
            type: 'full-time',
            requirements: ['Engineering degree', '3+ years experience', 'AutoCAD skills'],
            skills: ['CAD Software', 'Project Management', 'Quality Control', 'Technical Documentation'],
            experience: '3-5 years',
            salary: {
              min: 10000000,
              max: 18000000,
              currency: 'UZS'
            },
            contact: {
              email: 'careers@industrial.uz'
            },
            postedDate: '2024-01-10',
            deadline: '2024-02-10'
          },
          {
            _id: '3',
            title: 'Tourism Coordinator',
            company: 'Silk Road Tours',
            location: 'Samarkand',
            type: 'full-time',
            requirements: ['Tourism or Hospitality degree', '1+ years experience', 'Multilingual skills'],
            skills: ['Customer Service', 'Event Planning', 'Foreign Languages', 'Cultural Knowledge'],
            experience: '1-3 years',
            salary: {
              min: 6000000,
              max: 12000000,
              currency: 'UZS'
            },
            contact: {
              email: 'jobs@silkroadtours.uz',
              phone: '+998 66 234 5678'
            },
            postedDate: '2024-01-20',
            deadline: '2024-02-20'
          }
        ]
      });
    }, 500);
  });
};