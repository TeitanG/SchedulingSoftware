import { Route, Routes } from "react-router";
import { BookingPage } from "@/pages/BookingPage";
import { HomePage } from "@/pages/HomePage";
import { Layout } from "@/components/Layout";
import { NotFoundPage } from "@/pages/NotFoundPage";

function App() {
 return (

  <Routes>
   <Route element={<Layout />}>
    <Route path="/" element={<HomePage />}></Route>
    <Route path="/book/:slug" element={<BookingPage />} />
    <Route path="*" element={<NotFoundPage />}></Route>
   </Route>
  </Routes>

 )
}

export default App


