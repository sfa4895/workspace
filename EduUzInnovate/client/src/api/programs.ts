import api from './api';

export interface Program {
  _id: string;
  name: string;
  specialization: string;
  duration: number;
  nqfLevel: number;
  curriculum: string[];
  institutions: string[];
  admissionRequirements: string[];
  fees?: {
    contract: number;
    grants: number;
  };
}

// Description: Get all educational programs
// Endpoint: GET /api/programs
// Request: { filters?: { specialization?: string, nqfLevel?: number } }
// Response: { programs: Program[] }
export const getPrograms = (filters?: any) => {
  console.log('Fetching programs with filters:', filters);
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        programs: [
          {
            _id: '1',
            name: 'Computer Science',
            specialization: 'Information Technology',
            duration: 4,
            nqfLevel: 6,
            curriculum: ['Programming Fundamentals', 'Data Structures', 'Algorithms', 'Database Systems', 'Software Engineering'],
            institutions: ['1'],
            admissionRequirements: ['High School Diploma', 'Mathematics Proficiency', 'English Language Skills'],
            fees: {
              contract: 15000000,
              grants: 50
            }
          },
          {
            _id: '2',
            name: 'Mechanical Engineering',
            specialization: 'Engineering',
            duration: 4,
            nqfLevel: 7,
            curriculum: ['Engineering Mathematics', 'Thermodynamics', 'Materials Science', 'Machine Design', 'Manufacturing Processes'],
            institutions: ['1', '3'],
            admissionRequirements: ['High School Diploma', 'Physics and Mathematics', 'Technical Drawing Skills'],
            fees: {
              contract: 18000000,
              grants: 30
            }
          },
          {
            _id: '3',
            name: 'Tourism Management',
            specialization: 'Service Industry',
            duration: 3,
            nqfLevel: 5,
            curriculum: ['Tourism Geography', 'Hospitality Management', 'Marketing', 'Foreign Languages', 'Cultural Studies'],
            institutions: ['2'],
            admissionRequirements: ['High School Diploma', 'Language Skills', 'Communication Skills'],
            fees: {
              contract: 12000000,
              grants: 25
            }
          }
        ]
      });
    }, 700);
  });
};