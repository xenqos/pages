#!/usr/bin/perl
#-----------------------------------------------------------

use strict;
use warnings;
use utf8;
use feature 'state';

#-----------------------------------------------------------

my $dir_prefix       = '../../zones';
my $dir_templates    = '../../templates';
my $dir_name_pages   = 'pages';
my $dir_name_sources = 'sources';
my $dir_name_sounds  = 'sounds';
my $file_name_index  = 'index.html';
my $file_name_page   = 'page.html';

my $file_books_index = './books.txt';

my $ext_html         = 'html';
my $ext_sound        = '';
my @ext_codecs       = ('opus', 'aac', 'm4a', 'mp3');

#-----------------------------------------------------------


#-----------------------------------------------------------

sub main
{
  open(my $file_handle, '<:utf8', $file_books_index) or die $!;
  my @books = map  { chomp; my @f = split /;/; s/^\s+|\s+$//g for @f; \@f } grep { /\S/ && !/^\s*#+/ } <$file_handle>;

  binmode STDOUT, ':utf8';

  foreach my $book (@books)
  {
    my ($path, $status, $title) = @$book;
    unless (defined $status && defined $path && defined $title) { next; }
    next if $status eq "0";
    print "$path - $title\n";
  }
}

#-----------------------------------------------------------

main();

#-----------------------------------------------------------
