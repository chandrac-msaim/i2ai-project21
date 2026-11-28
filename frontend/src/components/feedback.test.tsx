import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { ExplanationText, WeekSummaryLine } from './ui'
import { enrollmentLabel } from '../lib/format'

describe('enrollmentLabel', () => {
  it('shows enrollment, capacity and seats left', () => {
    expect(enrollmentLabel({ seats_left: 2, capacity: 30, enrolled: 28 })).toBe('28 / 30 enrolled · 2 seats left')
  })
  it('says Full when no seat is left', () => {
    expect(enrollmentLabel({ seats_left: 0, capacity: 30, enrolled: 30 })).toBe('30 / 30 enrolled · Full')
  })
  it('falls back to seats only without capacity, and to nothing for no limit', () => {
    expect(enrollmentLabel({ seats_left: 1 })).toBe('1 seat left')
    expect(enrollmentLabel({ seats_left: null })).toBeNull()
  })
})

describe('ExplanationText', () => {
  it('renders the first line as a paragraph and "- " lines as list items', () => {
    render(<ExplanationText text={'Built from your plan.\n- 48 units.\n- Elective Applied NLP: matches your interest in NLP.'} />)
    expect(screen.getByText('Built from your plan.').tagName).toBe('P')
    expect(screen.getAllByRole('listitem').map((li) => li.textContent)).toEqual(['48 units.', 'Elective Applied NLP: matches your interest in NLP.'])
  })
  it('has a fallback for an empty explanation', () => {
    render(<ExplanationText text={null} />)
    expect(screen.getByText('No explanation was saved for this schedule.')).toBeTruthy()
  })
})

describe('WeekSummaryLine', () => {
  const summary = { class_days: ['Mon', 'Wed'], campus_days: ['Mon'], weekly_hours: 7.2, in_person_courses: 1, hybrid_courses: 0, remote_courses: 1, courses_without_times: 0 }
  it('shows days on campus, class days and hours', () => {
    render(<WeekSummaryLine summary={summary} />)
    const text = screen.getByTestId('week-summary').textContent ?? ''
    expect(text).toContain('1 day on campus (Mon)')
    expect(text).toContain('classes on Mon, Wed')
    expect(text).toContain('7.2 hours of class per week')
  })
  it('renders nothing without a summary', () => {
    const { container } = render(<WeekSummaryLine summary={null} />)
    expect(container.firstChild).toBeNull()
  })
})
