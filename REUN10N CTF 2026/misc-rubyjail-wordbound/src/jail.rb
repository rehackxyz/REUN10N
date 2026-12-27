#!/usr/bin/env ruby
# paperdesk console 1.1 — one Ruby expression per connection.
#
# The blocklist is word-anchored on purpose: it was written to stop method
# calls like `system(...)`, not to police string contents.
BAN = /\b(system|exec|spawn|fork|eval|open|read|write|require|load|send|public_send|method|call|instance_eval|class_eval|Kernel|File|IO|Dir|flag|cat)\b/

STDOUT.sync = true
puts "paperdesk console 1.1 (ruby #{RUBY_VERSION})"
print "One expression per line.\n> "

line = $stdin.gets
exit(0) if line.nil?
src = line.strip

if (m = BAN.match(src))
  puts "blocked: #{m[0]} is not allowed"
  exit(0)
end
if src.include?("`") || src.include?("\\")
  puts "blocked: backtick and backslash are not allowed"
  exit(0)
end
if src.length > 600
  puts "blocked: too long"
  exit(0)
end

begin
  result = eval(src, binding, "console", 1)
  puts(result.inspect) unless result.nil?
rescue Exception => e # rubocop:disable Lint/RescueException
  puts "error: #{e.class}: #{e.message}"
end
