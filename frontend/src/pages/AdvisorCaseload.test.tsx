import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, expect, it, vi } from 'vitest'
import AdvisorCaseload, { PAGE_SIZE } from './AdvisorCaseload'

vi.mock('../components/TopBar', () => ({
  AdvisorTopBar: () => null,
  PageShell: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
}))

// 23 students: 3 pages of 10. Every 5th student has a risk flag, so the "Flagged" filter has 5 rows (one page).
const students = Array.from({ length: 23 }, (_, i) => {
  const n = String(i + 1).padStart(2, '0')
  return {
    student_id: `S10${n}`, first_name: `First${n}`, last_name: `Last${n}`, track_code: 'AIM12', entry_term: 'F26',
    units_completed: '18', units_in_progress: '30', qpa: '3.40', min_qpa: '3.00', total_units: 144,
    university_name: 'Carnegie Mellon University', program_title: 'MS AIM', below_min_qpa: false,
    open_flags: i % 5 === 0 ? 1 : 0, flag_codes: i % 5 === 0 ? ['LOW_QPA'] : [], top_severity: null,
    schedule: null, unread_messages: 0,
  }
})

vi.mock('../api/useApi', () => ({
  useGet: () => ({
    loading: false, error: null, reload: vi.fn(),
    data: {
      advisor_name: 'Morgan Lee', advisor_title: 'Advisor', university: { name: 'Carnegie Mellon University' },
      programs: [{ program_code: 'AIM', title: 'MS AIM' }],
      metrics: { students: 23, with_risk_flags: 5, awaiting_review: 0, unread_messages: 0 },
      rows: students,
    },
  }),
}))

afterEach(cleanup)
const renderPage = () => render(<MemoryRouter><AdvisorCaseload /></MemoryRouter>)
const bodyRows = () => within(screen.getAllByRole('table')[0]).getAllByRole('row').slice(1) // without the header row

it('shows at most 10 students per page and says which ones', () => {
  renderPage()
  expect(PAGE_SIZE).toBe(10)
  expect(bodyRows()).toHaveLength(10)
  expect(screen.getByText('Showing 1-10 of 23 students')).toBeTruthy()
  expect(screen.getByText('First01 Last01')).toBeTruthy()
  expect(screen.queryByText('First11 Last11')).toBeNull()
})

it('moves between pages with Next, Previous and the page numbers', () => {
  renderPage()
  fireEvent.click(screen.getByRole('button', { name: 'Next' }))
  expect(screen.getByText('Showing 11-20 of 23 students')).toBeTruthy()
  expect(screen.getByText('First11 Last11')).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Page 3' }))
  expect(bodyRows()).toHaveLength(3) // the last page holds the remaining 3
  expect(screen.getByText('Showing 21-23 of 23 students')).toBeTruthy()
  expect((screen.getByRole('button', { name: 'Next' }) as HTMLButtonElement).disabled).toBe(true)
  fireEvent.click(screen.getByRole('button', { name: 'Previous' }))
  expect(screen.getByText('Showing 11-20 of 23 students')).toBeTruthy()
  expect(screen.getByRole('button', { name: 'Page 2' }).getAttribute('aria-current')).toBe('page')
})

it('goes back to page 1 when the filter or the search changes, and hides the pager when one page is enough', () => {
  renderPage()
  fireEvent.click(screen.getByRole('button', { name: 'Page 2' }))
  fireEvent.click(screen.getByRole('tab', { name: 'Flagged' }))
  expect(bodyRows()).toHaveLength(5)
  expect(screen.getByText(/Showing 1-5 of 5 students \(23 in your caseload\)/)).toBeTruthy()
  expect(screen.queryByRole('navigation', { name: 'Caseload pages' })).toBeNull()
  fireEvent.click(screen.getByRole('tab', { name: 'All' }))
  fireEvent.click(screen.getByRole('button', { name: 'Page 3' }))
  fireEvent.change(screen.getByPlaceholderText('Name or student ID'), { target: { value: 'Last07' } })
  expect(bodyRows()).toHaveLength(1)
  expect(screen.getByText('First07 Last07')).toBeTruthy()
})
