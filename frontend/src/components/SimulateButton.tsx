"use client";

type Props = {
  loading: boolean;
  onClick: () => void;
};

export default function SimulateButton({ loading, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      disabled={loading}
      className="flex items-center gap-2 px-5 py-2.5 rounded-lg bg-green-600 hover:bg-green-500 disabled:opacity-50 disabled:cursor-wait text-white font-semibold text-sm transition-colors"
    >
      {loading ? (
        <>
          <span className="animate-spin inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full" />
          Simulating…
        </>
      ) : (
        "Run Simulation"
      )}
    </button>
  );
}
