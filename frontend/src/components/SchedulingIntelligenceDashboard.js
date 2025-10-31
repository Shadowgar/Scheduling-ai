import React, { useCallback, useMemo, useState } from 'react';
import { apiFetch } from '../utils/api';

const initialWindow = {
    start: new Date().toISOString().slice(0, 10),
    end: new Date(Date.now() + 6 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10),
};

const defaultPolicyTerms = 'rest period, overtime, supervisor coverage';

const AssignmentRow = ({ assignment }) => (
    <tr className="border-b border-slate-200 text-left text-sm">
        <td className="px-2 py-2 font-medium">{assignment.officer_id}</td>
        <td className="px-2 py-2">{new Date(assignment.start).toLocaleString()}</td>
        <td className="px-2 py-2">{new Date(assignment.end).toLocaleString()}</td>
        <td className="px-2 py-2">{assignment.role}</td>
        <td className="px-2 py-2 text-slate-600">{assignment.reasoning}</td>
        <td className="px-2 py-2 text-xs text-indigo-600">{assignment.policy_references.join(', ')}</td>
    </tr>
);

const WorkflowSummaryCard = ({ title, value }) => (
    <div className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <h4 className="text-sm font-semibold text-slate-700">{title}</h4>
        <p className="mt-1 text-sm text-slate-600">{value}</p>
    </div>
);

function SchedulingIntelligenceDashboard() {
    const [scheduleWindow, setScheduleWindow] = useState(initialWindow);
    const [policyTerms, setPolicyTerms] = useState(defaultPolicyTerms);
    const [loading, setLoading] = useState(false);
    const [schedule, setSchedule] = useState(null);
    const [error, setError] = useState(null);

    const assignments = useMemo(() => schedule?.schedule?.plan?.assignments ?? [], [schedule]);
    const workflow = useMemo(() => schedule?.schedule?.workflow ?? null, [schedule]);

    const handleGenerate = useCallback(async () => {
        setLoading(true);
        setError(null);
        try {
            const response = await apiFetch('/api/schedule/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    window: scheduleWindow,
                    policy_terms: policyTerms.split(',').map(term => term.trim()).filter(Boolean),
                }),
            });
            const data = await response.json();
            if (!response.ok) {
                throw new Error(data?.error || 'Failed to generate schedule');
            }
            setSchedule(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }, [scheduleWindow, policyTerms]);

    const handleCallOff = useCallback(async () => {
        setLoading(true);
        setError(null);
        try {
            const response = await apiFetch('/api/schedule/calloff', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    officer_name: 'Placeholder Officer',
                    date: scheduleWindow.start,
                }),
            });
            const data = await response.json();
            if (!response.ok) {
                throw new Error(data?.error || 'Failed to process call-off');
            }
            setSchedule(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }, [scheduleWindow.start]);

    return (
        <div className="mx-auto flex w-full max-w-6xl flex-col gap-6 p-6">
            <header className="flex flex-col gap-2">
                <h2 className="text-2xl font-semibold text-slate-800">Scheduling Intelligence Dashboard</h2>
                <p className="text-sm text-slate-600">
                    Generate and audit AI-assisted schedules using historic data, officer preferences, and policy guidance.
                </p>
            </header>

            <section className="grid gap-4 rounded-lg border border-slate-200 bg-white p-4 shadow-sm md:grid-cols-4">
                <div className="flex flex-col gap-2">
                    <label className="text-xs font-semibold uppercase text-slate-500">Start Date</label>
                    <input
                        type="date"
                        className="rounded border border-slate-300 px-3 py-2 text-sm"
                        value={scheduleWindow.start}
                        onChange={(event) =>
                            setScheduleWindow((prev) => ({ ...prev, start: event.target.value }))
                        }
                    />
                </div>
                <div className="flex flex-col gap-2">
                    <label className="text-xs font-semibold uppercase text-slate-500">End Date</label>
                    <input
                        type="date"
                        className="rounded border border-slate-300 px-3 py-2 text-sm"
                        value={scheduleWindow.end}
                        onChange={(event) =>
                            setScheduleWindow((prev) => ({ ...prev, end: event.target.value }))
                        }
                    />
                </div>
                <div className="md:col-span-2">
                    <label className="text-xs font-semibold uppercase text-slate-500">Policy Terms</label>
                    <textarea
                        className="mt-2 h-20 w-full rounded border border-slate-300 px-3 py-2 text-sm"
                        value={policyTerms}
                        onChange={(event) => setPolicyTerms(event.target.value)}
                    />
                </div>
                <div className="flex gap-3 md:col-span-4">
                    <button
                        className="rounded bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-60"
                        onClick={handleGenerate}
                        disabled={loading}
                    >
                        {loading ? 'Generating…' : 'Generate Schedule'}
                    </button>
                    <button
                        className="rounded border border-amber-500 px-4 py-2 text-sm font-semibold text-amber-600 hover:bg-amber-50 disabled:cursor-not-allowed disabled:opacity-60"
                        onClick={handleCallOff}
                        disabled={loading}
                    >
                        {loading ? 'Recomputing…' : 'Handle Call-Off'}
                    </button>
                </div>
            </section>

            {error && (
                <div className="rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">
                    {error}
                </div>
            )}

            {schedule && (
                <section className="grid gap-6 md:grid-cols-[2fr_1fr]">
                    <div className="overflow-hidden rounded-lg border border-slate-200 bg-white shadow-sm">
                        <div className="border-b border-slate-200 bg-slate-50 px-4 py-3">
                            <h3 className="text-sm font-semibold text-slate-700">Generated Assignments</h3>
                        </div>
                        <div className="max-h-96 overflow-y-auto">
                            <table className="min-w-full divide-y divide-slate-200">
                                <thead className="bg-slate-50 text-xs uppercase text-slate-500">
                                    <tr>
                                        <th className="px-2 py-2 text-left">Officer</th>
                                        <th className="px-2 py-2 text-left">Start</th>
                                        <th className="px-2 py-2 text-left">End</th>
                                        <th className="px-2 py-2 text-left">Role</th>
                                        <th className="px-2 py-2 text-left">Reasoning</th>
                                        <th className="px-2 py-2 text-left">Policies</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {assignments.length === 0 && (
                                        <tr>
                                            <td colSpan={6} className="px-4 py-6 text-center text-sm text-slate-500">
                                                No assignments returned.
                                            </td>
                                        </tr>
                                    )}
                                    {assignments.map((assignment) => (
                                        <AssignmentRow key={`${assignment.officer_id}-${assignment.start}`} assignment={assignment} />
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>

                    <aside className="flex flex-col gap-4">
                        <div className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
                            <h3 className="text-sm font-semibold text-slate-700">Narrative</h3>
                            <p className="mt-2 text-sm text-slate-600">{schedule?.reasoning || 'No narrative available.'}</p>
                        </div>

                        {workflow && (
                            <div className="grid gap-3">
                                <WorkflowSummaryCard title="Ingestion" value={workflow.ingestion_summary} />
                                <WorkflowSummaryCard title="Officers" value={workflow.officer_summary} />
                                <WorkflowSummaryCard title="Policies" value={workflow.policy_summary} />
                                <WorkflowSummaryCard title="Reasoning" value={workflow.reasoning_summary} />
                                <WorkflowSummaryCard title="Compliance" value={workflow.compliance_notes} />
                            </div>
                        )}
                    </aside>
                </section>
            )}
        </div>
    );
}

export default SchedulingIntelligenceDashboard;
