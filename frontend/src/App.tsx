import { Route, Routes } from "react-router";
import { BookingPage } from "./pages/BookingPage";
import { HomePage } from "./pages/HomePage";
import { Layout } from "./components/Layout";

function App() {
 return (

  <Routes>
   <Route element={<Layout />}>
    <Route path="/" element={<HomePage />}></Route>
    <Route path="/book/:slug" element={<BookingPage />} />
    <Route path="*" element={<HomePage />}></Route>
   </Route>
  </Routes>

 )
}

export default App


