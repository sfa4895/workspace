import api from './api';

export interface Institution {
  _id: string;
  name: string;
  type: string;
  location: {
    region: string;
    district: string;
    address: string;
    coordinates: [number, number];
  };
  capacity: number;
  ownership: 'state' | 'private';
  programs: string[];
  facilities: string[];
  contact: {
    phone: string;
    email: string;
    website?: string;
  };
  statistics: {
    employmentRate: number;
    graduateCount: number;
  };
  image?: string;
}

// Description: Get all educational institutions
// Endpoint: GET /api/institutions
// Request: { filters?: { region?: string, district?: string, ownership?: string, facilities?: string[] } }
// Response: { institutions: Institution[] }
export const getInstitutions = (filters?: any) => {
  console.log('Fetching institutions with filters:', filters);
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        institutions: [
          {
            _id: '1',
            name: 'Tashkent State Technical University',
            type: 'Technical University',
            location: {
              region: 'Tashkent',
              district: 'Yunusabad',
              address: '2 Universitetskaya St, Tashkent',
              coordinates: [41.311081, 69.240562]
            },
            capacity: 15000,
            ownership: 'state',
            programs: ['Computer Science', 'Engineering', 'Architecture'],
            facilities: ['Library', 'Laboratory', 'Dormitory', 'Sports Complex'],
            contact: {
              phone: '+998 71 123 4567',
              email: 'info@tstu.uz',
              website: 'https://tstu.uz'
            },
            statistics: {
              employmentRate: 85,
              graduateCount: 2500
            },
            image: 'https://images.unsplash.com/photo-1562774053-701939374585?w=400'
          },
          {
            _id: '2',
            name: 'Samarkand Institute of Economics and Service',
            type: 'Economics Institute',
            location: {
              region: 'Samarkand',
              district: 'Central',
              address: '9 Shohruh St, Samarkand',
              coordinates: [39.627012, 66.975496]
            },
            capacity: 8000,
            ownership: 'state',
            programs: ['Economics', 'Business Administration', 'Tourism'],
            facilities: ['Library', 'Computer Lab', 'Conference Hall'],
            contact: {
              phone: '+998 66 234 5678',
              email: 'info@sies.uz'
            },
            statistics: {
              employmentRate: 78,
              graduateCount: 1200
            },
            image: 'https://images.unsplash.com/photo-1523050854058-8df90110c9f1?w=400'
          },
          {
            _id: '3',
            name: 'Bukhara Engineering-Technological Institute',
            type: 'Engineering Institute',
            location: {
              region: 'Bukhara',
              district: 'Central',
              address: '15 Mustaqillik St, Bukhara',
              coordinates: [39.768169, 64.422512]
            },
            capacity: 6000,
            ownership: 'state',
            programs: ['Mechanical Engineering', 'Chemical Technology', 'Food Technology'],
            facilities: ['Workshop', 'Laboratory', 'Library', 'Internship Center'],
            contact: {
              phone: '+998 65 345 6789',
              email: 'info@beti.uz'
            },
            statistics: {
              employmentRate: 82,
              graduateCount: 800
            },
            image: 'https://images.unsplash.com/photo-1498243691581-b145c3f54a5a?w=400'
          }
        ]
      });
    }, 800);
  });
};

// Description: Get institution by ID
// Endpoint: GET /api/institutions/:id
// Request: { id: string }
// Response: { institution: Institution }
export const getInstitutionById = (id: string) => {
  console.log('Fetching institution by ID:', id);
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve({
        institution: {
          _id: id,
          name: 'Tashkent State Technical University',
          type: 'Technical University',
          location: {
            region: 'Tashkent',
            district: 'Yunusabad',
            address: '2 Universitetskaya St, Tashkent',
            coordinates: [41.311081, 69.240562]
          },
          capacity: 15000,
          ownership: 'state',
          programs: ['Computer Science', 'Engineering', 'Architecture'],
          facilities: ['Library', 'Laboratory', 'Dormitory', 'Sports Complex'],
          contact: {
            phone: '+998 71 123 4567',
            email: 'info@tstu.uz',
            website: 'https://tstu.uz'
          },
          statistics: {
            employmentRate: 85,
            graduateCount: 2500
          },
          image: 'https://images.unsplash.com/photo-1562774053-701939374585?w=400'
        }
      });
    }, 500);
  });
};