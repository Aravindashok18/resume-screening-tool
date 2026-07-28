import { Routes, Route } from 'react-router-dom';
import Header from './components/Header';
import JobList from './pages/JobList';
import NewJob from './pages/NewJob';
import JobDetail from './pages/JobDetail';

export default function App() {
  return (
    <div>
      <Header />
      <Routes>
        <Route path="/" element={<JobList />} />
        <Route path="/jobs/new" element={<NewJob />} />
        <Route path="/jobs/:id" element={<JobDetail />} />
      </Routes>
    </div>
  );
}
