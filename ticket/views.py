from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.contrib import messages
from .filters import *
from .forms import *


def ticket_list(request):
    if request.user.is_admin:
        tickets = Ticket.objects.filter(is_reply=False).order_by('-created')
    else:
        tickets = Ticket.objects.filter(user=request.user, is_reply=False).order_by('-created')

    tickets_filter = TicketFilter(request.GET, queryset=tickets)

    paginator = Paginator(tickets_filter.qs, 10)
    page_num = request.GET.get('page')
    page_obj = paginator.get_page(page_num)

    query_params = request.GET.copy()
    query_params.pop('page', None)

    return render(
        request, 'ticket/list.html',
        {'tickets_filter': tickets_filter, 'page_num': page_num, 'page_obj': page_obj,
         'query_params': query_params.urlencode()}
    )


def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    form = AddReplyTicketForm()
    return render(request, 'ticket/details.html',
                  {'ticket': ticket, 'form': form})


def ticket_reply(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, is_reply=False)

    if request.method == 'POST':
        form = AddReplyTicketForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data
            Ticket.objects.create(
                user=request.user,
                subject=ticket.subject,
                status=ticket.status,
                text=data['text'],
                file=data['file'],
                reply=ticket,
                is_reply=True
            )
            return redirect('ticket:ticket_detail', ticket_id=ticket.id)
    return redirect('ticket:ticket_detail', ticket_id=ticket.id)


def ticket_add(request):
    if request.method == "POST":
        form = AddTicketForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            file = request.FILES.get('ticket_file')

            try:
                ticket = Ticket(
                    user_id=request.user.id,
                    subject=data['subject'],
                    text=data['text'],
                    file=file,
                )
                ticket.full_clean()
                ticket.save()
                messages.success(request, 'تیکت ثبت شد')
                return redirect('ticket:ticket_list')
            except ValidationError as e:
                for field, errors in e.message_dict.items():
                    for error in errors:
                        messages.error(request, error)

    else:
        form = AddTicketForm()
    return render(request, 'ticket/add.html',
                  {'form': form})


@staff_member_required
def ticket_status(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    if request.method == "POST":
        new_status = request.POST.get('status')
        ticket.status = new_status
        ticket.save()

        ticket.replies.all().update(status=new_status)
        return redirect('ticket:ticket_detail', ticket_id=ticket.id)
