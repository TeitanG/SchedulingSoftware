import { Route, Routes } from "react-router";
import { BookingPage } from "./pages/BookingPage";

function App() {
 return (
  <main>
   <Routes>
    <Route path="/book/:slug" element={<BookingPage />} />
   </Routes>
  </main>
 )
}

export default App


