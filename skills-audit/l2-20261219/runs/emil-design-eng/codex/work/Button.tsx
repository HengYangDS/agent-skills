export function Button({ children, onClick }: { children: React.ReactNode; onClick: () => void }) {
  return (
    <button onClick={onClick} style={{ background: '#111', color: '#fff', padding: '12px 20px', borderRadius: 8, transition: 'all 0.5s' }}>
      {children}
    </button>
  );
}
