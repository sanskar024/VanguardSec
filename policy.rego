package vanguard
import rego.v1
violations contains "IAM01" if { some p in input.permissions; contains(p,"*") }
violations contains "STO01" if input.public
violations contains "VOL01" if not input.encrypted
violations contains "IMG01" if input.registry != "lab.local"
violations contains "MCP01" if { some k in object.keys(input.tool_args); k != "resource" }
violations contains "MCP01" if { input.tool_args.resource != "reports" }

