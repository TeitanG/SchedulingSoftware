import { Route, Routes } from "react-router";
import { BookingPage } from "./pages/BookingPage";
import { HomePage } from "./pages/HomePage";

function App() {
 return (
  <main>
   <Routes>
    <Route path="/book/:slug" element={<BookingPage />} />
    <Route path="/" element={<HomePage />}></Route>
    <Route path="*" element={<HomePage />}></Route>
   </Routes>
  </main>
 )
}

export default App


