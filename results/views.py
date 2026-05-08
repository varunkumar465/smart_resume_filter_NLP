from django.shortcuts import render

def results_view(request):
    results = request.session.get('results', [])
    print("SESSION DATA IN RESULTS:", results)
    return render(request, 'results/results.html', {'results': results})