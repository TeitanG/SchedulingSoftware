import { Link, Outlet } from "react-router"

export const Layout = () => {
 return (
  <div className="min-h-screen bg-background">
   <header className="border-b">
    <div className="mx-auto max-w-3xl px-4 py-3">
     <Link to="/" className="font-bold">Agenda</Link>
    </div>
   </header>
   <main className="mx-auto max-w-3xl px-4 py-6">
    <Outlet />
   </main>
  </div>
 )
}