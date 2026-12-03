package fx

import (
	"testing"
	"time"
)

func TestNeedsRefresh(t *testing.T) {
	now := time.Date(2026, 12, 4, 10, 0, 0, 0, time.UTC)
	at := func(daysAgo int) *time.Time {
		v := time.Date(2026, 12, 4-daysAgo, 0, 0, 0, 0, time.UTC)
		return &v
	}
	for _, c := range []struct {
		name   string
		latest *time.Time
		want   bool
	}{
		{"no rates yet", nil, true},
		{"today", at(0), false},
		{"long weekend", at(3), false},
		{"over four days old", at(5), true},
	} {
		if got := NeedsRefresh(c.latest, now); got != c.want {
			t.Errorf("%s: NeedsRefresh = %v, want %v", c.name, got, c.want)
		}
	}
}
