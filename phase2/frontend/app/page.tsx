// T033 - Landing page (redirect to login - auth check happens client-side)

import { redirect } from 'next/navigation';

export default async function HomePage() {
  // Redirect to login page - client-side auth check will redirect to /tasks if authenticated
  redirect('/login');
}
