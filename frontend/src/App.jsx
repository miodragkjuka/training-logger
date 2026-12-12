import { useState, useEffect } from "react"; 

function App() {
  const [workouts, setWorkouts] = useState([]);

  useEffect(() => {
    fetch("http://localhost:5000/workouts?user_id=1")
      .then((response)=> response.json())
      .then((data) => setWorkouts(data));
  }, []);
  
  return(
    <div>
      <h1>Training Logger</h1>
      <ul>
        {workouts.map((workout)=> (
          <li key={workout.id}>
            {workout.date} - {workout.notes}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default App;