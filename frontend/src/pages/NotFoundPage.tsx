import { Button } from "@/components/ui/button"
import { Link } from "react-router"

export const NotFoundPage = () => {
 return (
  <section className="flex flex-col items-center text-center py-12">
   <h1 className="text-2xl font-bold mb-4">Página no encontrada</h1>
   <p className="mb-6">Revisa el link que te compartieron</p>
   <Button render={<Link to='/' />} nativeButton={false}>Volver al inicio</Button>
  </section>
 )
}

