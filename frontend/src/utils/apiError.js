export function getApiError(error) {
  const detail = error.response?.data?.detail

  if (typeof detail === 'string') {
    return detail
  }

  if (Array.isArray(detail)) {
    return detail.map(item => item.msg).join('. ')
  }

  if (!error.response) {
    return 'Unable to connect to the server. Please try again.'
  }

  return 'Something went wrong. Please try again.'
}