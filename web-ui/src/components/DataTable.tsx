interface DataTableProps {
  data: any[];
  isLoading?: boolean;
}

export default function DataTable({ data, isLoading }: DataTableProps) {
  if (isLoading) {
    return (
      <div className="data-table-loading">
        <div className="spinner"></div>
        <p>Loading data...</p>
      </div>
    );
  }

  if (!data || data.length === 0) {
    return (
      <div className="data-table-empty">
        <p>No data to display</p>
      </div>
    );
  }

  // Extract column headers from first record
  const columns = Object.keys(data[0]);

  return (
    <div className="data-table-container">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col}>{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((row, idx) => (
            <tr key={idx}>
              {columns.map((col) => (
                <td key={col}>
                  {typeof row[col] === 'object' 
                    ? JSON.stringify(row[col]) 
                    : String(row[col] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      <div className="data-table-footer">
        Showing {data.length} record{data.length !== 1 ? 's' : ''}
      </div>
    </div>
  );
}
