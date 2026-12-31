
function EmptyState({
  title = "No data found",
  message = "There is nothing to display yet.",
  actionLabel,
  onAction,
}) {
  return (
    <div className="empty-state">
      <h2>{title}</h2>
      <p>{message}</p>

      {actionLabel && onAction && (
        <button type="button" onClick={onAction}>
          {actionLabel}
        </button>
      )}
    </div>
  );
}

export default EmptyState;

