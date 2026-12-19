package health

// Status represents a minimal liveness payload for unsupported-language transparency checks.
type Status struct {
	Service string
	Ready   bool
}

func Check() Status {
	return Status{Service: "minipay-health", Ready: true}
}
