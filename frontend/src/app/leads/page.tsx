'use client';

import { useAuth } from '@/lib/auth';
import { useRouter } from 'next/navigation';

export default function LeadsPage() {
  const { user, logout } = useAuth();
  const router = useRouter();

  if (!user) {
    router.push('/login');
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex h-16 justify-between">
            <div className="flex">
              <div className="flex flex-shrink-0 items-center">
                <h1 className="text-xl font-bold">Insurance CRM</h1>
              </div>
              <div className="ml-6 flex space-x-8">
                <a href="/leads" className="inline-flex items-center border-b-2 border-blue-500 px-1 pt-1 text-sm font-medium">
                  Leads
                </a>
                <a href="/contracts" className="inline-flex items-center border-b-2 border-transparent px-1 pt-1 text-sm font-medium hover:border-gray-300">
                  Contracts
                </a>
              </div>
            </div>
            <div className="flex items-center">
              <span className="mr-4 text-sm text-gray-700">{user.full_name}</span>
              <button
                onClick={logout}
                className="rounded-md bg-red-600 px-3 py-2 text-sm text-white hover:bg-red-700"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-2xl font-bold">Leads</h2>
          <button className="rounded-md bg-blue-600 px-4 py-2 text-white hover:bg-blue-700">
            Add Lead
          </button>
        </div>

        <div className="rounded-lg bg-white p-6 shadow">
          <p className="text-gray-600">
            Lead management interface coming soon...
            <br />
            <br />
            The backend API is fully functional. You can:
            <ul className="mt-2 list-inside list-disc">
              <li>Create, read, update, and delete leads via /leads endpoints</li>
              <li>Upload and analyze contracts via /contracts endpoints</li>
              <li>Generate AI-powered recommendations via /leads/:id/recommendations</li>
            </ul>
            <br />
            Visit <a href="http://localhost:8000/docs" className="text-blue-600 underline">http://localhost:8000/docs</a> to explore the API.
          </p>
        </div>
      </main>
    </div>
  );
}
