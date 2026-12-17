import { useState } from "react";

// Empty input -> null (Postgres stores "no value"); otherwise "3" -> 3.
function toNumberOrNull(value) {
  return value === "" ? null : Number(value);
}

function Workout({ workout, onDelete, loadWorkouts }) {
  const [entries, setEntries] = useState([]);
  const [showEntries, setShowEntries] = useState(false);
  const [exerciseName, setExerciseName] = useState("");
  const [sets, setSets] = useState("");
  const [reps, setReps] = useState("");
  const [weight, setWeight] = useState("");
  const [notes, setNotes] = useState("");
  const [editingId, setEditingId] = useState(null);

  
  const [editExerciseName, setEditExerciseName] = useState("");
  const [editSets, setEditSets] = useState("");
  const [editReps, setEditReps] = useState("");
  const [editWeight, setEditWeight] = useState("");
  const [editNotes, setEditNotes] = useState("");

  const [editingWorkoutId, setEditingWorkoutId] = useState(null);
  const [editDate, setEditDate] = useState("");
  const [editWorkoutNotes, setEditWorkoutNotes] = useState("");


  

  function loadEntries() {
    fetch(`http://localhost:5000/workouts/${workout.id}/entries`)
      .then((response) => response.json())
      .then((data) => setEntries(data));
  }

  function handleClick() {
    loadEntries();
    setShowEntries(!showEntries);
  }

  function handleDelete(id){
    fetch(`http://localhost:5000/entries/${id}`, {
      method: "DELETE"
    })
      .then((response) => response.json())
      .then(() => {
        loadEntries();
      });
  }

  function addEntry(e) {
    e.preventDefault();

    fetch(`http://localhost:5000/workouts/${workout.id}/entries`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        exercise_name: exerciseName,
        sets: toNumberOrNull(sets),
        reps: toNumberOrNull(reps),
        weight: toNumberOrNull(weight),
        notes: notes === "" ? null : notes,
      }),
    })
      .then((response) => response.json())
      .then(() => {
        setExerciseName("");
        setSets("");
        setReps("");
        setWeight("");
        setNotes("");
        loadEntries();
      });
  }

  function saveWorkoutEdit(){
    fetch(`http://localhost:5000/workouts/${workout.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json"},
      body: JSON.stringify({
        date: editDate,
        notes: editWorkoutNotes,
      }),
    })
      .then((response) => response.json())
      .then(() => {
        setEditingWorkoutId(null);
        loadWorkouts();
      })
  }

  function saveEdit(id) {
    fetch(`http://localhost:5000/entries/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        exercise_name: editExerciseName,
        sets: toNumberOrNull(editSets),
        reps: toNumberOrNull(editReps),
        weight: toNumberOrNull(editWeight),
        notes: editNotes === "" ? null : editNotes,
      }),
    })
      .then((response) => response.json())
      .then(() => {
        setEditingId(null);
        loadEntries();
      });
  }

  return (
    <li>
      {workout.id === editingWorkoutId ? (
        <>
        <input
          type="date"
          value={editDate}
          onChange={(e) => setEditDate(e.target.value) }
        />
        <input
          type="text"
          value={editWorkoutNotes}
          onChange={(e) => setEditWorkoutNotes(e.target.value) }
        />
        <button onClick={() => saveWorkoutEdit(workout.id)}>Save</button>
        <button onClick={() => setEditingWorkoutId(null)}>Cancel</button>
        </>
      ):(
        <>
        {workout.date} — {workout.notes}
      <button onClick={handleClick}>
        {showEntries ? "Hide entries" : "Show entries"}
      </button>
      <button
      onClick={() => {
        setEditingWorkoutId(workout.id)
        setEditDate(workout.date)
        setEditWorkoutNotes(workout.notes)
      }}
      >Edit</button>
      <button onClick={() => onDelete(workout.id)}>Delete</button>
      </>
      )}
      {showEntries && (
        <>
          <form onSubmit={addEntry}>
            <input
              type="text"
              value={exerciseName}
              placeholder="Name"
              onChange={(e) => setExerciseName(e.target.value)}
              required
            />
            <input
              type="number"
              value={sets}
              placeholder="Sets"
              onChange={(e) => setSets(e.target.value)}
            />
            <input
              type="number"
              value={reps}
              placeholder="Reps"
              onChange={(e) => setReps(e.target.value)}
            />
            <input
              type="number"
              value={weight}
              placeholder="Weight"
              onChange={(e) => setWeight(e.target.value)}
            />
            <input
              type="text"
              value={notes}
              placeholder="Notes"
              onChange={(e) => setNotes(e.target.value)}
            />
            <button type="submit">Add Entry</button>
          </form>

          <ul>
            {entries.map((entry) =>
              entry.id === editingId ? (
                <li key={entry.id}>
                  <input
                    type="text"
                    value={editExerciseName}
                    onChange={(e) => setEditExerciseName(e.target.value)}
                  />
                  <input
                    type="number"
                    value={editSets}
                    onChange={(e) => setEditSets(e.target.value)}
                  />
                  <input
                    type="number"
                    value={editReps}
                    onChange={(e) => setEditReps(e.target.value)}
                  />
                  <input
                    type="number"
                    value={editWeight}
                    onChange={(e) => setEditWeight(e.target.value)}
                  />
                  <input
                    type="text"
                    value={editNotes}
                    onChange={(e) => setEditNotes(e.target.value)}
                  />
                  <button onClick={() => saveEdit(entry.id)}>Save</button>
                  <button onClick={() => setEditingId(null)}>Cancel</button>
                </li>
              ) : (
                <li key={entry.id}>
                  {entry.exercise_name}
                  {entry.sets != null && entry.reps != null && ` — ${entry.sets}x${entry.reps}`}
                  {entry.weight != null && ` — ${entry.weight} kg`}
                  {entry.notes && ` — ${entry.notes}`}
                  <button onClick={() => handleDelete(entry.id)}>Delete</button>
                  <button
                    onClick={() => {
                      setEditingId(entry.id);
                      setEditExerciseName(entry.exercise_name);
                      setEditSets(entry.sets ?? "");
                      setEditReps(entry.reps ?? "");
                      setEditWeight(entry.weight ?? "");
                      setEditNotes(entry.notes ?? "");
                    }}
                  >
                    Edit
                  </button>
                </li>
              )
            )}
          </ul>
        </>
      )}
    </li>
  );
}

export default Workout;
