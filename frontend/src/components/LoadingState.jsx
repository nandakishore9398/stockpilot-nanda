
function LoadingState({ message = "Loading..." }) {
  return (
    <div className="loading-state" role="status">
      <p>{message}</p>
    </div>
  );
}

export default LoadingState;
